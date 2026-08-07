"""
Sangraha corpus analysis
========================

WHAT THIS DOES
--------------
For each Indian language in AI4Bharat's Sangraha corpus, this script measures:

  1. How the "verified" split decomposes by SOURCE (web / pdf / speech),
     in rows, bytes and words -- using the undocumented `type` column.

  2. Tokenizer FERTILITY (tokens per word) for each source type, under
     whichever tokenizers you configure. Published fertility numbers are
     FLORES-200 averages; these are measured on the actual corpus.

  3. Fertility on ROMANISED Indic (Latin script) vs the native script,
     using the synthetic split, which ships the same content in both.
     No published measurement of this exists.

  4. An extrapolation from the sampled shard to the whole language,
     converting AI4Bharat's published token counts into YOUR tokenizer's
     token counts.

WHY IT MATTERS
--------------
Published corpus sizes are stated in the corpus author's own tokenizer.
Under a different tokenizer the same text is a different number of tokens.
Bytes and words are tokenizer-independent; tokens are not. Any lane budget
written in someone else's tokens is denominated in a currency you don't use.

Steps 1-3 are MEASURED. Step 4 is EXTRAPOLATED and its assumptions are
stated in the output.

REQUIREMENTS
------------
    pip install huggingface_hub pyarrow pandas transformers sentencepiece

Some tokenizers (Gemma, Llama) are gated: accept the licence on the model
page while logged in, then run `huggingface-cli login`. The script skips
tokenizers it cannot load rather than failing.

USAGE
-----
    python sangraha_analysis.py                    # all 12 languages
    python sangraha_analysis.py --langs asm ori    # just two
    python sangraha_analysis.py --skip-romanised   # skip step 3
"""

import argparse
import json
import random
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

REPO = "ai4bharat/sangraha"
OUT_DIR = Path("sangraha_analysis_output")

# Tokenizers to measure. Add or remove freely -- failures are skipped.
# The vocab size is for reporting only; it is not read from the model.
TOKENIZERS = {
    "gemma-3":  ("google/gemma-3-1b-pt", 262_144),   # gated: accept licence first
    "sarvam-1": ("sarvamai/sarvam-1", 68_096),
    "llama-3.1": ("meta-llama/Llama-3.1-8B", 128_256),  # gated
}

# Sampling for the fertility measurement. Tokenizing entire shards is slow
# and unnecessary -- fertility is a ratio and converges quickly.
SAMPLE_DOCS_PER_TYPE = 200
MAX_CHARS_PER_DOC = 10_000
RANDOM_SEED = 42

# Language codes.
#
# NOTE: Sangraha uses DIFFERENT codes for the same language across configs.
# Odia is `ori` in verified/unverified but `ory` in synthetic; Nepali is
# `nep` vs `npi`. This is exactly the class of silent language-code bug that
# corrupts per-language accounting, so the mapping is explicit here rather
# than assumed.
#
# Format: verified_code -> (display name, synthetic native split, synthetic latin split)
LANGUAGES = {
    "hin": ("Hindi",     "hin_Deva", "hin_Latn"),
    "ben": ("Bengali",   "ben_Beng", "ben_Latn"),
    "tam": ("Tamil",     "tam_Taml", "tam_Latn"),
    "tel": ("Telugu",    "tel_Telu", "tel_Latn"),
    "mal": ("Malayalam", "mal_Mlym", "mal_Latn"),
    "mar": ("Marathi",   "mar_Deva", "mar_Latn"),
    "guj": ("Gujarati",  "guj_Gujr", "guj_Latn"),
    "urd": ("Urdu",      "urd_Arab", "urd_Latn"),
    "kan": ("Kannada",   "kan_Knda", "kan_Latn"),
    "pan": ("Punjabi",   "pan_Guru", "pan_Latn"),
    "ori": ("Odia",      "ory_Orya", "ory_Latn"),   # <-- ori vs ory
    "asm": ("Assamese",  "asm_Beng", "asm_Latn"),
}

# Published per-language, per-source token counts, in MILLIONS, from
# IndicLLMSuite (arXiv:2403.06350) Table 2 -- the arXiv version only; the
# ACL version does not contain this table. Counted with AI4Bharat's own
# tokenizer, stated fertility 1.3-2.79 across languages.
PUBLISHED_TOKENS_M = {
    "hin": {"web": 9312.5, "pdf": 2435.7, "speech": 869.0},
    "ben": {"web": 6398.8, "pdf": 4132.5, "speech":  73.0},
    "tam": {"web": 3345.3, "pdf":  611.1, "speech":  28.6},
    "tel": {"web": 2934.8, "pdf":  753.3, "speech":  18.5},
    "mal": {"web": 2539.5, "pdf":   78.8, "speech": 112.4},
    "mar": {"web": 2415.5, "pdf":  397.2, "speech":  14.2},
    "guj": {"web": 2370.2, "pdf": 1256.6, "speech":  21.0},
    "urd": {"web": 1836.5, "pdf": 1798.4, "speech":  23.1},
    "kan": {"web": 1415.1, "pdf":  350.2, "speech":  12.9},
    "pan": {"web":  863.1, "pdf":  211.6, "speech":   0.5},
    "ori": {"web":  653.3, "pdf":  523.3, "speech":   0.4},
    "asm": {"web":  128.6, "pdf":  162.9, "speech":   0.6},
}


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def load_tokenizers():
    """Load each configured tokenizer. Skip any that fail (gated, missing)."""
    from transformers import AutoTokenizer

    loaded = {}
    for name, (repo_id, vocab) in TOKENIZERS.items():
        try:
            loaded[name] = AutoTokenizer.from_pretrained(repo_id)
            print(f"  loaded {name:<10} ({repo_id}, vocab ~{vocab:,})")
        except Exception as exc:
            print(f"  SKIPPED {name:<10} -- {type(exc).__name__}: "
                  f"{str(exc)[:110]}")
    if not loaded:
        print("  WARNING: no tokenizers loaded; fertility columns will be empty.")
    return loaded


def list_shards(config, split):
    """
    Return [(path, size_in_bytes), ...] for one config/split, WITHOUT
    downloading anything. Sizes come from the repo tree API and are
    compressed parquet sizes -- used only to estimate what fraction of a
    language a single shard represents.
    """
    api = HfApi()
    prefix = f"{config}/{split}/"
    tree = api.list_repo_tree(REPO, repo_type="dataset", path_in_repo=prefix,
                              recursive=True)
    shards = [(f.path, f.size) for f in tree
              if f.path.endswith(".parquet") and getattr(f, "size", None)]
    return sorted(shards)


def scan_shard(path, has_type_column=True):
    """
    Stream one parquet shard and accumulate per-source-type counts.

    Streams in batches rather than loading the whole file, so memory stays
    bounded regardless of shard size. Also builds a reservoir sample of
    documents per type for the fertility step.

    Returns (counts_dict, samples_dict).
    """
    random.seed(RANDOM_SEED)

    counts = {}    # type -> {rows, bytes, words}
    samples = {}   # type -> list of text
    seen = {}      # type -> how many rows seen (for reservoir sampling)

    columns = ["text", "type"] if has_type_column else ["text"]
    parquet_file = pq.ParquetFile(path)

    for batch in parquet_file.iter_batches(batch_size=2000, columns=columns):
        texts = batch.column("text").to_pylist()
        types = (batch.column("type").to_pylist() if has_type_column
                 else ["all"] * len(texts))

        for text, source_type in zip(texts, types):
            if not text:
                continue
            source_type = source_type or "unknown"

            bucket = counts.setdefault(source_type,
                                       {"rows": 0, "bytes": 0, "words": 0})
            bucket["rows"] += 1
            bucket["bytes"] += len(text.encode("utf-8"))
            bucket["words"] += len(text.split())

            # Reservoir sampling: every document has an equal chance of
            # ending up in the sample, without knowing the total in advance.
            seen[source_type] = seen.get(source_type, 0) + 1
            pool = samples.setdefault(source_type, [])
            snippet = text[:MAX_CHARS_PER_DOC]
            if len(pool) < SAMPLE_DOCS_PER_TYPE:
                pool.append(snippet)
            else:
                j = random.randint(0, seen[source_type] - 1)
                if j < SAMPLE_DOCS_PER_TYPE:
                    pool[j] = snippet

    return counts, samples


def measure_fertility(samples, tokenizers):
    """
    Tokens per word, per tokenizer, for each source type.

    Words are whitespace-delimited, which is the convention published
    fertility numbers use and is valid for the space-separated scripts
    here. Both numerator and denominator come from the same sampled text,
    so the ratio is internally consistent.
    """
    results = {}
    for source_type, texts in samples.items():
        if not texts:
            continue
        words = sum(len(t.split()) for t in texts)
        row = {"sample_docs": len(texts), "sample_words": words}
        for name, tok in tokenizers.items():
            n_tokens = sum(len(tok.encode(t, add_special_tokens=False))
                           for t in texts)
            row[f"fert_{name}"] = round(n_tokens / words, 3) if words else None
        results[source_type] = row
    return results


# ---------------------------------------------------------------------------
# STEP 1-2: VERIFIED SPLIT -- SOURCE DECOMPOSITION AND FERTILITY
# ---------------------------------------------------------------------------

def analyse_verified(lang_code, tokenizers):
    """Download one shard of verified/<lang>, measure it, extrapolate."""
    name, _, _ = LANGUAGES[lang_code]
    print(f"\n[{lang_code}] {name} -- verified split")

    shards = list_shards("verified", lang_code)
    if not shards:
        print("  no shards found; skipping")
        return []

    total_bytes = sum(size for _, size in shards)
    shard_path, shard_size = shards[0]
    print(f"  {len(shards)} shards, {total_bytes/1e9:.2f} GB total")
    print(f"  sampling {shard_path} ({shard_size/1e6:.0f} MB)")

    local = hf_hub_download(REPO, shard_path, repo_type="dataset")
    counts, samples = scan_shard(local)
    fertility = measure_fertility(samples, tokenizers)

    # Scale factor: what fraction of the language this one shard represents.
    # Based on COMPRESSED parquet size, so it assumes roughly uniform
    # compression across shards. Approximate -- flagged as such in output.
    scale = total_bytes / shard_size if shard_size else 1.0

    shard_total_bytes = sum(c["bytes"] for c in counts.values())
    rows = []

    for source_type, c in sorted(counts.items()):
        published_m = PUBLISHED_TOKENS_M.get(lang_code, {}).get(source_type)
        fert = fertility.get(source_type, {})

        # Estimated total words in this (language, source) across all shards.
        est_words_m = c["words"] * scale / 1e6

        row = {
            "lang": lang_code,
            "language": name,
            "source": source_type,
            # --- measured on the sampled shard ---
            "shard_rows": c["rows"],
            "shard_bytes": c["bytes"],
            "shard_words": c["words"],
            "shard_byte_share_pct": round(100 * c["bytes"] / shard_total_bytes, 1),
            "shard_row_share_pct": round(
                100 * c["rows"] / sum(x["rows"] for x in counts.values()), 1),
            "mean_doc_bytes": round(c["bytes"] / c["rows"]),
            # --- published, for comparison ---
            "published_tokens_M_ai4bharat": published_m,
            # --- extrapolated ---
            "est_total_words_M": round(est_words_m, 1),
        }

        # AI4Bharat's implied fertility for this cell: their published token
        # count divided by our estimated word count. A sanity check -- it
        # should land inside their stated 1.3-2.79 range.
        if published_m and est_words_m:
            row["implied_fert_ai4bharat"] = round(published_m / est_words_m, 3)

        # Convert published tokens into each of our tokenizers' tokens.
        for tok_name in tokenizers:
            f = fert.get(f"fert_{tok_name}")
            row[f"fert_{tok_name}"] = f
            if f and est_words_m:
                row[f"est_tokens_M_{tok_name}"] = round(est_words_m * f, 1)

        row["sample_docs"] = fert.get("sample_docs")
        rows.append(row)

    for r in rows:
        print(f"    {r['source']:<7} "
              f"bytes {r['shard_byte_share_pct']:>5.1f}%  "
              f"rows {r['shard_row_share_pct']:>5.1f}%  "
              f"est {r['est_total_words_M']:>8.1f}M words")

    return rows


# ---------------------------------------------------------------------------
# STEP 3: ROMANISED vs NATIVE SCRIPT
# ---------------------------------------------------------------------------

def analyse_romanised(lang_code, tokenizers):
    """
    Compare fertility on the same content in native script vs Latin script.

    The synthetic config ships English Wikimedia translated into each
    language (native script) and then transliterated (Latin script), so the
    two splits are the same underlying content. That makes the fertility
    difference attributable to script rather than to content.
    """
    name, native_split, latin_split = LANGUAGES[lang_code]
    print(f"\n[{lang_code}] {name} -- romanised vs native script")

    rows = []
    for label, split in (("native", native_split), ("romanised", latin_split)):
        shards = list_shards("synthetic", split)
        if not shards:
            print(f"  {label}: split '{split}' not found; skipping")
            continue

        local = hf_hub_download(REPO, shards[0][0], repo_type="dataset")
        # The synthetic config has no `type` column -- only doc_id and text.
        counts, samples = scan_shard(local, has_type_column=False)
        fert = measure_fertility(samples, tokenizers).get("all", {})

        row = {"lang": lang_code, "language": name, "script": label,
               "split": split,
               "shard_words": counts.get("all", {}).get("words"),
               "shard_bytes": counts.get("all", {}).get("bytes")}
        row.update({k: v for k, v in fert.items() if k.startswith("fert_")})
        rows.append(row)

        ferts = "  ".join(f"{k[5:]}={v}" for k, v in fert.items()
                          if k.startswith("fert_"))
        print(f"  {label:<10} {ferts}")

    return rows


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--langs", nargs="+", default=list(LANGUAGES),
                        help="language codes (default: all 12)")
    parser.add_argument("--skip-romanised", action="store_true")
    args = parser.parse_args()

    OUT_DIR.mkdir(exist_ok=True)

    print("Loading tokenizers")
    tokenizers = load_tokenizers()

    verified_rows, romanised_rows = [], []
    for lang in args.langs:
        if lang not in LANGUAGES:
            print(f"\nunknown language code '{lang}'; skipping")
            continue
        try:
            verified_rows += analyse_verified(lang, tokenizers)
            if not args.skip_romanised:
                romanised_rows += analyse_romanised(lang, tokenizers)
        except Exception as exc:
            print(f"  ERROR on {lang}: {type(exc).__name__}: {exc}")

    if verified_rows:
        df = pd.DataFrame(verified_rows)
        df.to_csv(OUT_DIR / "verified_by_source.csv", index=False)
        print(f"\nwrote {OUT_DIR/'verified_by_source.csv'}  ({len(df)} rows)")

        # Web-only totals per language -- the conservative Indic supply figure.
        web = df[df["source"] == "web"]
        cols = ["language", "est_total_words_M", "published_tokens_M_ai4bharat"]
        cols += [c for c in df.columns if c.startswith("est_tokens_M_")]
        print("\nWEB-ONLY SUPPLY BY LANGUAGE")
        print(web[cols].to_string(index=False))

    if romanised_rows:
        rdf = pd.DataFrame(romanised_rows)
        rdf.to_csv(OUT_DIR / "romanised_vs_native.csv", index=False)
        print(f"\nwrote {OUT_DIR/'romanised_vs_native.csv'}  ({len(rdf)} rows)")

    # Record the assumptions alongside the numbers, so a reader of the CSV
    # knows what is measured and what is inferred.
    (OUT_DIR / "method.json").write_text(json.dumps({
        "measured": [
            "rows, bytes, words per source type, from one full shard per language",
            "tokens per word per tokenizer, from a reservoir sample of that shard",
        ],
        "extrapolated": [
            "est_total_words_M scales the sampled shard by "
            "(total compressed bytes of all shards / compressed bytes of sampled shard); "
            "assumes uniform compression and representative shard contents",
            "est_tokens_M_* = est_total_words_M * measured fertility",
        ],
        "published_source": "arXiv:2403.06350 Table 2 (arXiv version only), "
                            "counted with AI4Bharat's own tokenizer",
        "sample_docs_per_type": SAMPLE_DOCS_PER_TYPE,
        "max_chars_per_doc": MAX_CHARS_PER_DOC,
        "seed": RANDOM_SEED,
    }, indent=2))
    print(f"wrote {OUT_DIR/'method.json'}")


if __name__ == "__main__":
    main()