"""
Sangraha FULL scan -- exact counts, no extrapolation
====================================================

Scans EVERY shard of one language's verified split and counts rows, bytes
and words per source type exactly. This replaces the one-shard extrapolation
in sangraha_analysis.py for languages where shard 0 was unrepresentative.

Built for the Urdu problem: the extrapolated estimate implied an AI4Bharat
fertility of 0.95 tokens/word, which is impossible (<1.0), meaning shard 0's
web/pdf mix did not match the language's true mix. A full scan has no scale
factor, so the sanity gate below is decisive.

SANITY GATE: published_tokens / measured_words must land inside AI4Bharat's
stated fertility range (1.3 - 2.79) per source type. PASS/FAIL is printed
and saved. A FAIL after a FULL scan would mean the published Table 2 number
itself is questionable -- that is a finding, not an error.

Disk: shards are downloaded to a scratch dir and DELETED after scanning
(pass --keep-files to keep them). Urdu is roughly 25-30 GB of transfer but
never more than one shard on disk at a time.

Usage:
    python scripts/sangraha_full_scan.py                 # default: urd
    python scripts/sangraha_full_scan.py --lang ben
    python scripts/sangraha_full_scan.py --lang urd --max-shards 5
"""

import argparse
import json
import random
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

REPO = "ai4bharat/sangraha"
SAMPLE_DOCS_PER_TYPE = 300      # reservoir for fertility measurement
MAX_CHARS_PER_DOC = 10_000
SEED = 42

# AI4Bharat's stated tokenizer fertility range (paper footnote 2).
GATE_LO, GATE_HI = 1.3, 2.79

# Published per-source token counts (millions), arXiv:2403.06350 Table 2.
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

TOKENIZERS = {                   # optional; skipped cleanly if not loadable
    "gemma-4": ["google/gemma-4-31B", "google/gemma-4-31B-it"],
    "gemma-3": ["google/gemma-3-27b-pt", "google/gemma-3-1b-pt"],
    "sarvam-1": ["sarvamai/sarvam-1"],
}


def load_tokenizers():
    from transformers import AutoTokenizer
    out = {}
    for label, repos in TOKENIZERS.items():
        for r in repos:
            try:
                out[label] = AutoTokenizer.from_pretrained(r)
                print(f"  tokenizer {label} <- {r}")
                break
            except Exception:
                continue
    return out


def scan_file(path, counts, samples, seen):
    """Stream one parquet file, accumulating into shared dicts."""
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=2000, columns=["text", "type"]):
        for text, t in zip(batch.column("text").to_pylist(),
                           batch.column("type").to_pylist()):
            if not text:
                continue
            t = t or "unknown"
            c = counts.setdefault(t, {"rows": 0, "bytes": 0, "words": 0})
            c["rows"] += 1
            c["bytes"] += len(text.encode("utf-8"))
            c["words"] += len(text.split())
            # reservoir sample
            seen[t] = seen.get(t, 0) + 1
            pool = samples.setdefault(t, [])
            snip = text[:MAX_CHARS_PER_DOC]
            if len(pool) < SAMPLE_DOCS_PER_TYPE:
                pool.append(snip)
            else:
                j = random.randint(0, seen[t] - 1)
                if j < SAMPLE_DOCS_PER_TYPE:
                    pool[j] = snip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="urd", choices=sorted(PUBLISHED_TOKENS_M))
    ap.add_argument("--max-shards", type=int, default=None)
    ap.add_argument("--keep-files", action="store_true")
    args = ap.parse_args()

    random.seed(SEED)
    out_dir = Path(f"full_scan_output/{args.lang}")
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch = out_dir / "scratch"
    scratch.mkdir(exist_ok=True)

    api = HfApi()
    tree = api.list_repo_tree(REPO, repo_type="dataset",
                              path_in_repo=f"verified/{args.lang}/",
                              recursive=True)
    shards = sorted(f.path for f in tree if f.path.endswith(".parquet"))
    if args.max_shards:
        shards = shards[: args.max_shards]
    print(f"[{args.lang}] {len(shards)} shards to scan")

    counts, samples, seen = {}, {}, {}
    for i, shard in enumerate(shards, 1):
        local = hf_hub_download(REPO, shard, repo_type="dataset",
                                local_dir=scratch)
        scan_file(local, counts, samples, seen)
        if not args.keep_files:
            Path(local).unlink(missing_ok=True)
        done_words = sum(c["words"] for c in counts.values())
        print(f"  [{i}/{len(shards)}] {shard}  cumulative words {done_words/1e6:.1f}M")

    # ---- fertility on the reservoir samples (optional) -------------------
    toks = load_tokenizers()
    fert = {}
    for t, texts in samples.items():
        words = sum(len(x.split()) for x in texts)
        fert[t] = {}
        for label, tok in toks.items():
            n = sum(len(tok.encode(x, add_special_tokens=False)) for x in texts)
            fert[t][label] = round(n / words, 3) if words else None

    # ---- sanity gate -----------------------------------------------------
    published = PUBLISHED_TOKENS_M[args.lang]
    rows, gate_all = [], True
    print(f"\n{'type':<8}{'words_M':>10}{'pub_tokens_M':>14}{'implied_fert':>14}  gate")
    for t, c in sorted(counts.items()):
        words_m = c["words"] / 1e6
        pub = published.get(t)
        implied = round(pub / words_m, 3) if pub and words_m else None
        ok = implied is not None and GATE_LO <= implied <= GATE_HI
        gate_all &= bool(ok or implied is None)
        print(f"{t:<8}{words_m:>10.1f}{pub or 0:>14.1f}"
              f"{implied if implied else float('nan'):>14}  "
              f"{'PASS' if ok else 'FAIL' if implied else '—'}")
        rows.append({"lang": args.lang, "source": t,
                     "rows": c["rows"], "bytes": c["bytes"],
                     "words": c["words"],
                     "published_tokens_M": pub,
                     "implied_fertility_ai4bharat": implied,
                     "gate": "PASS" if ok else ("FAIL" if implied else "n/a"),
                     **{f"fert_{k}": v for k, v in fert.get(t, {}).items()}})

    result = {
        "lang": args.lang,
        "shards_scanned": len(shards),
        "exact_scan": args.max_shards is None,
        "gate_overall": "PASS" if gate_all else "FAIL",
        "gate_range": [GATE_LO, GATE_HI],
        "by_source": rows,
        "note": ("Exact full-corpus counts; no extrapolation. Implied "
                 "fertility = published Table 2 tokens / measured words."),
    }
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2))

    import csv
    with open(out_dir / "by_source.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\ngate overall: {result['gate_overall']}")
    print(f"wrote {out_dir}/summary.json and by_source.csv")


if __name__ == "__main__":
    main()
