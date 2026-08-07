"""
Work-queue token counter
========================

Counts bytes, words, and tokens for the datasets in the work queue whose
token counts are NOT PUBLISHED. Produces the numbers the M1 ledger needs
under the agentic and reasoning lanes.

How it counts: every string anywhere in a row (recursively, through nested
dicts/lists) is concatenated and measured. For conversation/trajectory
datasets that is the right supply measure -- it is what would land in
training. JSON-encoded tool schemas count as the literal text they are.

Modes per dataset:
  full   -- iterate every row; exact totals. Used for the small sets.
  sample -- stream a shuffled sample of N rows, report per-row stats, and
            extrapolate total = mean_tokens_per_row x total_rows (marked
            EST in the output). Used for OpenThoughts3, which is large.

Licence notes are carried into the output CSV -- xlam-60k and APIGen-MT are
CC-BY-NC, which matters for a released model and belongs in the ledger cell.

Requirements:
    pip install -U datasets transformers huggingface_hub
    huggingface-cli login          # xlam-60k is gated: accept terms on HF first

Usage:
    python scripts/workqueue_token_counter.py                 # all datasets
    python scripts/workqueue_token_counter.py --only xlam60k apigen_mt
    python scripts/workqueue_token_counter.py --sample-size 3000
"""

import argparse
import csv
import itertools
import json
import statistics
from pathlib import Path

OUT = Path("token_counts_output")

# name -> spec. licence field is a note for the ledger, not enforcement.
DATASETS = {
    "xlam60k": {
        "repo": "Salesforce/xlam-function-calling-60k", "split": "train",
        "mode": "full", "licence": "CC-BY-NC-4.0 (gated) — NC conflicts with a released commercial model",
        "lane": "agentic (single-turn FC)",
    },
    "apigen_mt": {
        "repo": "Salesforce/APIGen-MT-5k", "split": "train",
        "mode": "full", "licence": "CC-BY-NC-4.0 — same NC conflict",
        "lane": "agentic (multi-step)",
    },
    "toolbench": {
        "repo": "tuandunghcmut/toolbench-v1", "split": "train",
        "mode": "full", "licence": "Apache-2.0 (mirror of OpenBMB/ToolBench)",
        "lane": "agentic (mixed single/multi-step)",
    },
    "glaive_fc2": {
        "repo": "lilacai/glaive-function-calling-v2-sharegpt", "split": "train",
        "mode": "full", "licence": "Apache-2.0",
        "lane": "agentic (single-turn FC, some multi-turn)",
    },
    "openthoughts3": {
        "repo": "open-thoughts/OpenThoughts3-1.2M", "split": "train",
        "mode": "sample", "licence": "open (check card)",
        "lane": "reasoning traces",
    },
}

TOKENIZER_CANDIDATES = ["google/gemma-4-31B", "google/gemma-4-31B-it",
                        "google/gemma-3-27b-pt", "google/gemma-3-1b-pt"]


def load_tokenizer():
    from transformers import AutoTokenizer
    for repo in TOKENIZER_CANDIDATES:
        try:
            tok = AutoTokenizer.from_pretrained(repo)
            print(f"tokenizer <- {repo}")
            return tok, repo
        except Exception:
            continue
    print("WARNING: no tokenizer loaded; token columns will be empty "
          "(bytes/words still counted)")
    return None, None


def collect_strings(obj, parts):
    """Recursively gather every string in a row."""
    if isinstance(obj, str):
        parts.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_strings(v, parts)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            collect_strings(v, parts)


def measure_row(row, tok):
    parts = []
    collect_strings(row, parts)
    text = "\n".join(parts)
    b = len(text.encode("utf-8"))
    w = len(text.split())
    t = len(tok.encode(text, add_special_tokens=False)) if tok else None
    return b, w, t


def total_rows_of(repo, split):
    """Row count from dataset metadata, if published."""
    try:
        from datasets import load_dataset_builder
        b = load_dataset_builder(repo)
        return b.info.splits[split].num_examples
    except Exception:
        return None


def count_dataset(name, spec, tok, sample_size):
    from datasets import load_dataset
    repo, split = spec["repo"], spec["split"]
    print(f"\n[{name}] {repo} ({spec['mode']})")

    per_row_tokens, B = [], {"bytes": 0, "words": 0, "tokens": 0}
    rows_counted = 0

    try:
        if spec["mode"] == "full":
            ds = load_dataset(repo, split=split)
            iterator = ds
        else:
            ds = load_dataset(repo, split=split, streaming=True)
            iterator = itertools.islice(
                ds.shuffle(seed=42, buffer_size=10_000), sample_size)
    except Exception as exc:
        print(f"  LOAD FAILED: {type(exc).__name__}: {str(exc)[:140]}")
        return {"dataset": name, "repo": repo, "status": f"load failed: {type(exc).__name__}",
                "licence": spec["licence"], "lane": spec["lane"]}

    for row in iterator:
        b, w, t = measure_row(row, tok)
        B["bytes"] += b
        B["words"] += w
        if t is not None:
            B["tokens"] += t
            per_row_tokens.append(t)
        rows_counted += 1
        if rows_counted % 10_000 == 0:
            print(f"  {rows_counted} rows...")

    total = total_rows_of(repo, split) if spec["mode"] == "sample" else rows_counted
    mean_t = (B["tokens"] / rows_counted) if (per_row_tokens and rows_counted) else None
    est_total_tokens = (round(mean_t * total) if (spec["mode"] == "sample"
                        and mean_t and total) else
                        (B["tokens"] if per_row_tokens else None))

    result = {
        "dataset": name, "repo": repo, "lane": spec["lane"],
        "mode": spec["mode"], "status": "ok",
        "rows_counted": rows_counted, "total_rows": total,
        "bytes_counted": B["bytes"], "words_counted": B["words"],
        "tokens_counted": B["tokens"] if per_row_tokens else None,
        "mean_tokens_per_row": round(mean_t, 1) if mean_t else None,
        "median_tokens_per_row": (statistics.median(per_row_tokens)
                                  if per_row_tokens else None),
        "total_tokens": est_total_tokens,
        "total_is_estimate": spec["mode"] == "sample",
        "licence": spec["licence"],
    }
    print(f"  rows {rows_counted}"
          + (f" of {total}" if total and total != rows_counted else "")
          + (f"  mean {result['mean_tokens_per_row']} tok/row"
             f"  total {'~' if result['total_is_estimate'] else ''}"
             f"{(est_total_tokens or 0)/1e6:.1f}M tokens" if mean_t else ""))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", choices=sorted(DATASETS), default=None)
    ap.add_argument("--sample-size", type=int, default=2000)
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    tok, tok_repo = load_tokenizer()

    results = []
    for name, spec in DATASETS.items():
        if args.only and name not in args.only:
            continue
        results.append(count_dataset(name, spec, tok, args.sample_size))

    (OUT / "summary.json").write_text(json.dumps(
        {"tokenizer": tok_repo, "results": results}, indent=2))
    keys = sorted({k for r in results for k in r})
    with open(OUT / "token_counts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(results)
    print(f"\nwrote {OUT}/token_counts.csv and summary.json")


if __name__ == "__main__":
    main()
