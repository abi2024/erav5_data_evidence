# corrections.md — append these entries (2026-08-06, from research passes 1–2)

- **ANI v. OpenAI is no longer merely "pending":** Delhi HC refused ANI's
  interim injunction on 24 Jul 2026 (2026 DHC 5900, 135pp). Prima facie:
  storing works for training falls under Copyright Act §52(1)(a) — not
  infringement. INTERIM ONLY; main suit continues. Supersedes any earlier
  "unsettled, litigation live" framing. Quotes so far are secondary
  (LiveLaw/ThePrint) — primary order unverified.
- **eGyanKosh is NOT CC-licensed.** Portal asserts "all rights reserved by
  IGNOU." Our research prompt's CC-BY-NC-SA premise was wrong. Closed source.
- **NCERT is legally closed** for derivation/translation/commercial use
  (explicit prohibition + Apr 2024 enforcement notice). Any plan assuming
  NCERT textbook ingestion is dead on arrival.
- **Never sum Indic corpora.** MixMinMatch (arXiv 2512.18834, pending our
  verification): joint dedup of major Hindi web corpora removes 41.5% of
  tokens; Sangraha-U↔CulturaX overlap up to 81%. Sangraha-VERIFIED overlaps
  ≤11% with web corpora — the most additive Hindi source. Ledger reports
  deduplicated unions or ranges, never sums.
- **FineWeb-2 publishes WORDS, not tokens** (3.339T words). Third parties
  misreport this as tokens. FineWeb v1 is now >18.5T tokens (was 15T).
- **tau3-bench does not exist.** tau2 is current (airline 50 / retail 114 /
  telecom 114). Terminal-Bench: cite v2.0 (89 tasks); "2.1" is an incremental
  leaderboard entry.
- **ParamBench = 17,275 Hindi MCQs / 21 subjects** (v2). A stale 11.5K/16-
  subject abstract circulates — do not use it. Same class of error: MILU is
  >150K collected / ~80K test; DeepScaleR is exactly 40,315.
- **Llama 4 has no official technical report.** Blog only; vocab size never
  officially stated. Every Llama 4 spec in our files is third-party.
- **IndicMMLU-Pro is machine-translated MMLU-Pro** (IndicTrans2 +
  back-translation QA). It measures translated knowledge, not India-centric
  worldview. MILU remains the worldview instrument. [own analysis]
- **xlam-60k and APIGen-MT are CC-BY-NC** — licence conflict for a released
  commercial model. The two best-documented agentic sets are non-commercial.
- **Three predicted empties now CONFIRMED as findings:** no India-centric
  preference dataset; no Indian-language RLVR bank; no standard Hinglish/
  code-mixed benchmark. All three are citable gaps (and the third pairs with
  our romanised fertility measurement).
- **Nemotron counts confirmed:** CC-Math-v1 = 133B; CC-Code-v1 = 427.9B.
  These leave Tier-2 limbo once spot-checked against the HF cards.
