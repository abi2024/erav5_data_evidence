"""
FineWeb-2 language distribution -- fetch and filter
===================================================

Downloads the official per-language distribution CSV from the FineWeb-2
GitHub repo and extracts the rows for our twelve languages + English.
Fills the one missing FineWeb-2 ledger cell (exact Assamese words/bytes)
and gives an authoritative words/docs/disk row for every language.

Remember for the ledger: FineWeb-2 publishes WORDS, not tokens, and its
Hindi overlaps Sangraha-U by ~46% (MixMinMatch) -- these rows enter the
ledger as union math, never added to Sangraha.

Usage:
    python scripts/fineweb2_langdist.py
"""

import json
from pathlib import Path

import pandas as pd
import requests

OUT = Path("fineweb2_output")

# Codes as FineWeb-2 uses them (lang_Script).
TARGETS = ["eng_Latn", "hin_Deva", "ben_Beng", "tam_Taml", "tel_Telu",
           "mal_Mlym", "mar_Deva", "guj_Gujr", "urd_Arab", "kan_Knda",
           "pan_Guru", "ory_Orya", "asm_Beng"]

CANDIDATE_URLS = [
    "https://raw.githubusercontent.com/huggingface/fineweb-2/main/fineweb2-language-distribution.csv",
    "https://raw.githubusercontent.com/huggingface/fineweb-2/master/fineweb2-language-distribution.csv",
]


def find_csv_via_api():
    """If the direct guesses 404, list the repo root and find any CSV."""
    r = requests.get("https://api.github.com/repos/huggingface/fineweb-2/contents/",
                     timeout=30)
    r.raise_for_status()
    for item in r.json():
        if item.get("name", "").endswith(".csv"):
            return item["download_url"]
    return None


def fetch_csv():
    for url in CANDIDATE_URLS:
        r = requests.get(url, timeout=60)
        if r.ok and r.text.strip():
            return url, r.text
    url = find_csv_via_api()
    if url:
        r = requests.get(url, timeout=60)
        if r.ok:
            return url, r.text
    raise SystemExit(
        "Could not locate the distribution CSV automatically.\n"
        "Open https://github.com/huggingface/fineweb-2 , find the language-"
        "distribution CSV, download it manually into fineweb2_output/ , and "
        "re-run with the file present."
    )


def main():
    OUT.mkdir(exist_ok=True)
    local = OUT / "language_distribution_full.csv"

    if local.exists():
        print(f"using existing {local}")
        text = local.read_text(encoding="utf-8")
        source = "local file"
    else:
        source, text = fetch_csv()
        local.write_text(text, encoding="utf-8")
        print(f"fetched from {source}")

    df = pd.read_csv(local)
    print(f"columns: {list(df.columns)}  rows: {len(df)}")

    # Match our codes wherever they appear (column naming varies).
    mask = df.apply(lambda row: any(code in str(v) for v in row.values
                                    for code in TARGETS), axis=1)
    hits = df[mask].copy()
    hits.to_csv(OUT / "language_distribution_targets.csv", index=False)

    print(f"\n{len(hits)} matching rows -> {OUT}/language_distribution_targets.csv")
    print(hits.to_string(index=False))

    asm = hits[hits.apply(lambda r: "asm_Beng" in str(r.values), axis=1)]
    (OUT / "assamese_row.json").write_text(
        json.dumps({"source": source,
                    "row": asm.to_dict("records")}, indent=2, default=str))
    if len(asm):
        print("\nASSAMESE (the missing ledger cell):")
        print(asm.to_string(index=False))
    else:
        print("\nAssamese row not found under 'asm_Beng' — check the codes "
              "in the full CSV.")


if __name__ == "__main__":
    main()
