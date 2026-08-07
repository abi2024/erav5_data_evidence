"""
Step 2 (v2): Tokenizer fertility benchmark
==========================================

v2 fixes two datasets-5.x breakages from the first run:
  - FLORES is now read from parquet files fetched directly with
    hf_hub_download -- no dataset scripts (datasets 5.x removed them).
  - Code/math datasets use namespaced repo IDs (bare names no longer
    resolve in datasets 5.x).

BEFORE RUNNING: accept the terms once, logged in, at
    https://huggingface.co/datasets/openlanguagedata/flores_plus
(flores_plus is gated; the script prints a clear message if not accepted.)

Measures: FLORES-200 dev+devtest fertility (tokens/word) for 12 Indian
languages + English; code/math efficiency (tokens/char) on HumanEval, MBPP,
GSM8K; vocabulary overlap between tokenizer pairs. All saved to
fertility_output/.
"""

import json
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

OUT = Path("fertility_output")

TOKENIZERS = {
    "gemma-4":    ["google/gemma-4-31B", "google/gemma-4-31B-it"],
    "gemma-3":    ["google/gemma-3-27b-pt", "google/gemma-3-1b-pt"],
    "sarvam-1":   ["sarvamai/sarvam-1"],
    "sarvam-30b": ["sarvamai/sarvam-30b"],
    "llama-3.1":  ["meta-llama/Llama-3.1-8B"],   # gated; skipped if inaccessible
}

# (iso_639_3, iso_15924) -> display name. Matches flores_plus columns AND
# the lang_Script filename convention, whichever layout the repo uses.
FLORES_LANGS = {
    ("eng", "Latn"): "English",
    ("hin", "Deva"): "Hindi",
    ("ben", "Beng"): "Bengali",
    ("tam", "Taml"): "Tamil",
    ("tel", "Telu"): "Telugu",
    ("mal", "Mlym"): "Malayalam",
    ("mar", "Deva"): "Marathi",
    ("guj", "Gujr"): "Gujarati",
    ("urd", "Arab"): "Urdu",
    ("kan", "Knda"): "Kannada",
    ("pan", "Guru"): "Punjabi",
    ("ory", "Orya"): "Odia",
    ("asm", "Beng"): "Assamese",
}

FLORES_REPO = "openlanguagedata/flores_plus"

# Namespaced IDs for datasets 5.x.
CODE_MATH = {
    "humaneval": ("openai/openai_humaneval", None, "test",
                  ["prompt", "canonical_solution"]),
    "mbpp":      ("google-research-datasets/mbpp", "full", "test",
                  ["text", "code"]),
    "gsm8k":     ("openai/gsm8k", "main", "test", ["question", "answer"]),
}

OVERLAP_PAIRS = [("gemma-4", "sarvam-30b"), ("gemma-3", "sarvam-30b"),
                 ("gemma-3", "gemma-4"), ("gemma-3", "sarvam-1")]


def load_tokenizers():
    from transformers import AutoTokenizer
    loaded = {}
    for label, repos in TOKENIZERS.items():
        for repo in repos:
            try:
                loaded[label] = AutoTokenizer.from_pretrained(repo)
                print(f"  {label:<10} <- {repo}  (vocab {len(loaded[label]):,})")
                break
            except Exception:
                continue
        if label not in loaded:
            print(f"  {label:<10} SKIPPED")
    return loaded


# ---------------------------------------------------------------------------
# FLORES via direct parquet download (no dataset scripts)
# ---------------------------------------------------------------------------

def flores_load_all():
    """
    Return {(iso639_3, iso15924): [sentences]} for dev+devtest.

    Self-detecting: handles parquet (split-level with iso columns, or
    per-language files), JSONL, and raw FLORES text files (.dev/.devtest,
    one sentence per line). Tries the main branch first, then HF's
    auto-converted parquet branch. If nothing matches, dumps the repo tree
    to fertility_output/ so the layout can be read directly.
    """
    import json as _json
    api = HfApi()
    OUT.mkdir(exist_ok=True)

    for revision in (None, "refs/convert/parquet"):
        tag = "main" if revision is None else "convert"
        try:
            tree = list(api.list_repo_tree(FLORES_REPO, repo_type="dataset",
                                           recursive=True, revision=revision))
        except Exception as exc:
            if revision is None:
                print(f"  cannot list {FLORES_REPO} ({type(exc).__name__}) -- "
                      "if this mentions gating, accept the terms at "
                      f"https://huggingface.co/datasets/{FLORES_REPO}")
            continue

        paths = [f.path for f in tree if "." in f.path.rsplit("/", 1)[-1]]
        (OUT / f"flores_tree_{tag}.txt").write_text("\n".join(paths))

        candidates = [p for p in paths if "dev" in p.lower() and
                      p.rsplit(".", 1)[-1].lower() in
                      ("parquet", "jsonl", "json", "tsv", "txt", "dev", "devtest")]
        if not candidates:
            continue

        # Per-language files? restrict downloads to our 13. Split-level
        # files (no lang code in name)? take them all, capped for safety.
        by_name = [p for p in candidates if any(
            f"{a}_{b}" in p for (a, b) in FLORES_LANGS)]
        use = by_name if by_name else candidates[:60]
        print(f"  [{tag}] {len(use)} FLORES data files")

        texts = {k: [] for k in FLORES_LANGS}
        for path in use:
            local = hf_hub_download(FLORES_REPO, path, repo_type="dataset",
                                    revision=revision)
            ext = path.rsplit(".", 1)[-1].lower()
            if ext == "parquet":
                table = pq.read_table(local)
                cols = set(table.column_names)
                if {"iso_639_3", "iso_15924", "text"} <= cols:
                    df = table.select(
                        ["iso_639_3", "iso_15924", "text"]).to_pandas()
                    for key in FLORES_LANGS:
                        sub = df[(df["iso_639_3"] == key[0]) &
                                 (df["iso_15924"] == key[1])]
                        texts[key] += [t for t in sub["text"] if t]
                elif "text" in cols:
                    for key in FLORES_LANGS:
                        if f"{key[0]}_{key[1]}" in path:
                            texts[key] += [t for t in
                                           table.column("text").to_pylist() if t]
            elif ext in ("jsonl", "json"):
                lines = open(local, encoding="utf-8").read().splitlines()
                for line in lines:
                    if not line.strip():
                        continue
                    try:
                        obj = _json.loads(line)
                    except Exception:
                        continue
                    t = obj.get("text")
                    if not t:
                        continue
                    key = (obj.get("iso_639_3"), obj.get("iso_15924"))
                    if key in texts:
                        texts[key].append(t)
                    else:
                        for k in FLORES_LANGS:
                            if f"{k[0]}_{k[1]}" in path:
                                texts[k].append(t)
                                break
            else:  # raw text: one sentence per line, language from filename
                for key in FLORES_LANGS:
                    if f"{key[0]}_{key[1]}" in path:
                        texts[key] += [l for l in
                                       open(local, encoding="utf-8")
                                       .read().splitlines() if l.strip()]
                        break

        if any(texts.values()):
            found = sum(1 for v in texts.values() if v)
            print(f"  sentences loaded for {found}/{len(texts)} languages "
                  f"(expect ~2009 each for dev+devtest)")
            return texts

    raise SystemExit(
        "FLORES data not located on either branch. The repo listing was "
        "written to fertility_output/flores_tree_main.txt -- paste its first "
        "30 lines and the loader can be pointed at the exact files.")


def flores_fertility(tokenizers):
    all_texts = flores_load_all()
    rows = []
    for key, name in FLORES_LANGS.items():
        sents = all_texts.get(key, [])
        if not sents:
            print(f"  {name}: no sentences found; skipped")
            continue
        words = sum(len(t.split()) for t in sents)
        row = {"lang": f"{key[0]}_{key[1]}", "language": name,
               "sentences": len(sents), "words": words}
        for label, tok in tokenizers.items():
            n = sum(len(tok.encode(t, add_special_tokens=False))
                    for t in sents)
            row[label] = round(n / words, 3)
        rows.append(row)
        ferts = "  ".join(f"{k}={row[k]}" for k in tokenizers if k in row)
        print(f"  {name:<10} ({len(sents)} sents)  {ferts}")
    return pd.DataFrame(rows)


def code_math_efficiency(tokenizers):
    from datasets import load_dataset
    rows = []
    for name, (repo, config, split, fields) in CODE_MATH.items():
        try:
            ds = (load_dataset(repo, config, split=split) if config
                  else load_dataset(repo, split=split))
        except Exception as exc:
            print(f"  {name}: load failed ({type(exc).__name__}: "
                  f"{str(exc)[:90]}); skipped")
            continue
        texts = ["\n".join(str(ex[f]) for f in fields if ex.get(f))
                 for ex in ds]
        chars = sum(len(t) for t in texts)
        row = {"dataset": name, "examples": len(texts), "chars": chars}
        for label, tok in tokenizers.items():
            n = sum(len(tok.encode(t, add_special_tokens=False))
                    for t in texts)
            row[label] = round(n / chars, 4)
        rows.append(row)
        effs = "  ".join(f"{k}={row[k]}" for k in tokenizers if k in row)
        print(f"  {name:<10} ({len(texts)} ex)  {effs}")
    return pd.DataFrame(rows)


def vocab_overlap(tokenizers):
    vocabs = {label: tok.get_vocab() for label, tok in tokenizers.items()}
    results = {}
    for a, b in OVERLAP_PAIRS:
        if a not in vocabs or b not in vocabs:
            continue
        va, vb = vocabs[a], vocabs[b]
        shared = set(va) & set(vb)
        same_id = sum(1 for t in shared if va[t] == vb[t])
        results[f"{a} vs {b}"] = {
            f"vocab_{a}": len(va), f"vocab_{b}": len(vb),
            "shared_strings": len(shared),
            "shared_frac_of_smaller": round(len(shared) / min(len(va), len(vb)), 4),
            "same_id_frac_of_shared": (round(same_id / len(shared), 4)
                                       if shared else None),
        }
        r = results[f"{a} vs {b}"]
        print(f"  {a} vs {b}: shared {r['shared_frac_of_smaller']:.1%}, "
              f"same-id {r['same_id_frac_of_shared']:.1%}")
    return results


def main():
    OUT.mkdir(exist_ok=True)
    print("Loading tokenizers")
    tokenizers = load_tokenizers()
    if not tokenizers:
        raise SystemExit("No tokenizers loaded.")

    print("\nFLORES-200 fertility (tokens/word, dev+devtest)")
    flores_df = flores_fertility(tokenizers)
    flores_df.to_csv(OUT / "fertility_flores.csv", index=False)

    print("\nCode/math efficiency (tokens/char)")
    cm_df = code_math_efficiency(tokenizers)
    cm_df.to_csv(OUT / "fertility_code_math.csv", index=False)

    print("\nVocabulary overlap")
    overlap = vocab_overlap(tokenizers)
    (OUT / "vocab_overlap.json").write_text(json.dumps(overlap, indent=2))

    if not flores_df.empty:
        cols = ["language"] + [k for k in tokenizers if k in flores_df.columns]
        recap = flores_df[cols].to_string(index=False)
        (OUT / "recap.txt").write_text(recap)
        print("\n" + recap)
    print(f"\nAll results in {OUT}/")


if __name__ == "__main__":
    main()