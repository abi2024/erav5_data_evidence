"""
Romanised vs native -- the one-table summary
============================================

Reads sangraha_analysis_output/romanised_vs_native.csv (already produced)
and prints one table: per language, per tokenizer, native fertility vs
romanised fertility and the delta. Saves it as markdown for the report's
"measured, not cited" box.

If romanised <= native across the board, the finding writes itself:
romanised Indic -- how most people actually type -- is not a fertility
problem; native script is. (Caveat to keep: this is transliterated
Wikimedia, not organic Hinglish.)

Usage:
    python scripts/romanised_report.py
    python scripts/romanised_report.py --csv path/to/romanised_vs_native.csv
"""

import argparse
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv",
                    default="sangraha_analysis_output/romanised_vs_native.csv")
    args = ap.parse_args()

    df = pd.read_csv(args.csv)
    fert_cols = [c for c in df.columns if c.startswith("fert_")]
    if not fert_cols:
        raise SystemExit(f"no fert_* columns in {args.csv}")

    rows = []
    for lang, g in df.groupby("language", sort=False):
        nat = g[g["script"] == "native"]
        rom = g[g["script"] == "romanised"]
        if nat.empty or rom.empty:
            continue
        row = {"language": lang}
        for c in fert_cols:
            n, r = nat.iloc[0][c], rom.iloc[0][c]
            if pd.notna(n) and pd.notna(r) and n:
                tok = c.replace("fert_", "")
                row[f"{tok}_native"] = round(n, 2)
                row[f"{tok}_romanised"] = round(r, 2)
                row[f"{tok}_delta_pct"] = round(100 * (r - n) / n, 1)
        rows.append(row)

    out = pd.DataFrame(rows)
    print(out.to_string(index=False))

    # Verdict line: does romanised win everywhere?
    delta_cols = [c for c in out.columns if c.endswith("_delta_pct")]
    all_cheaper = bool((out[delta_cols] <= 0).all().all())
    print("\nromanised <= native for every language and tokenizer:",
          all_cheaper)

    md = Path(args.csv).parent / "romanised_summary.md"
    md.write_text(out.to_markdown(index=False)
                  + f"\n\nromanised <= native everywhere: {all_cheaper}\n")
    print(f"wrote {md}")


if __name__ == "__main__":
    main()
