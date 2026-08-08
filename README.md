# era-v5-evidence

Evidence base for the ERA V5 Session 3 assignment (40B India-first model:
data plan, cleaning, testing, fertility → vocab size) and the downstream
S4–S6 / real-run work. **Everything here is tiered by provenance, not topic**
— the tier tells you what a number licenses you to say.

| Tier | Meaning | Rule |
|---|---|---|
| **0** | Measured by us (script + output committed together) | citable as fact, with method |
| **1** | Verified against primary source, receipts on file | citable; quote lives in the file |
| **2** | Research-tool output, unpromoted | never enters a report |
| **3** | corrections.md — dead claims | check before citing any older doc |
| P | Parked — S4–S6 material | pointer sentence at most in S3 |

Last updated: **2026-08-08**
Deliverable: **S3 report complete** (`index.html` — every figure final;
publish steps in Open actions).

**Post-S3, this repo is the substrate for S4–S6.** `measurements/scripts/`
is already the S4 cleaning-pipeline skeleton (streaming parquet, per-source
grouping, byte/word accounting); the Tier-0 CSV schema is a first draft of
S6's manifest fields. Don't rebuild what's here.

---

## Ledger

### Tier 0 — measurements (`measurements/`)

| Artifact | Date | What it established | Status |
|---|---|---|---|
| `sangraha_analysis_output/` | 08-05 | `type` field = per-doc web/pdf/speech tag (undocumented anywhere); per-language web-only supply, 12 langs; fertility on real web text reproduces instructor Table 4 within 7% | ✅ (Urdu superseded by the full scan below — the estimate was sound) |
| `sangraha_analysis_output/romanised_vs_native.csv` + `romanised_summary.md` | 08-05/08 | Romanised vs native fertility, 12 langs — first measurement anywhere. Cost tracks script coverage (Hindi +33% ↔ Odia −48% on the 262K base); early "romanised ≤ native" generalization retracted | ✅ |
| Assamese full 3-shard count | 08-05 | web 47.6% / pdf 52.1% / speech 0.2% by BYTES; rows-vs-bytes trap measured at 2.7× | ✅ |
| `gemma_spec_output/` | 08-06 | Gemma 4 31B: hidden **5376**, **tie_word_embeddings=True**, embed+head **1.409B = 3.52% of 40B**; raw configs saved | ✅ |
| `fertility_output/` | 08-07 | Full FLORES dev+devtest grid, 13 langs × 4 tokenizers; code/math tokens/char; vocab-overlap matrix | ✅ |
| `fineweb2_output/` | 08-07 | Official per-language words/docs/bytes incl. **Assamese 98.0M words**; `_removed` sizes (they ARE published); Dravidian removal rates | ✅ |
| `token_counts_output/` | 08-08 | OpenThoughts3 ≈ **18.0B** (EST, 2K-row sample; **median 17.3K** tok/trace, left-skewed → no short band in the open supply) · ToolBench **511.8M** · Glaive **121.8M** · APIGen-MT **33.1M** (NC) · xlam gated-NC, uncounted. **Agentic total 667M / 634M licence-clean = 27× smaller than reasoning.** First counts anywhere | ✅ |
| `full_scan_output/urd/` | 08-08 | Exact 27/27-shard counts: **1,932.7M web words**. Gate FAIL is the finding — the published Table 2 Urdu row fails reconciliation (web implied fertility 0.95; speech ~10× short; PDF reconciles at 1.34) | ✅ |
| `requirements.lock.txt` | 08-07 | Environment pin for all Tier-0 numbers | ✅ |

Scripts (all in `measurements/scripts/`, run from `measurements/`):
`sangraha_analysis.py` · `gemma_spec.py` · `fertility_benchmark.py` (v3) ·
`sangraha_full_scan.py` · `workqueue_token_counter.py` ·
`fineweb2_langdist.py` · `romanised_report.py`

### Tier 1 — verified sources (`verified/`)

| File | Status |
|---|---|
| `arxiv-2605.12715-mixture-repetition.md` | ✅ main body verified verbatim · **open: §22 / §19.5 / §19.6 — HTML truncates, use the PDF** |
| `arxiv-2605.29379-brahmic-tokenizer.md` | ✅ Table 4 + Table 11 verbatim; instructor-provenance flag inside |
| `arxiv-2403.06350-sangraha.md` | ✅ Table 1/2 semantics; Verified ≠ native; our Urdu reconciliation failure |
| `arxiv-2512.18834-mixminmatch.md` | ✅ paper confirmed real (Alrashed & Orabona) · **the 40%+ headline is stated for ARABIC; the Hindi 41.5% is still unverified** |
| `misc-verified-facts.md` | ✅ Gemma 4 · Trillion-7B · Magic Correlations (with weak-design caveats) · SWE-bench retirement · Nemotron counts |

### Tier 2 — unverified (`unverified/`)

| File | Notes |
|---|---|
| `2026-08-06_pass1_assignment-gaps.md` | ✅ filed · verify-first: ANI primary order; OLMo 3 recipe |
| `2026-08-06_pass2_real-run.md` | ✅ filed · §1,§3 fed S3; §2,4–8 parked · MixMinMatch partly promoted (see `verified/`) — **the Hindi 41.5% and the pairwise overlap table remain unverified** |
| original deep-research brief | superseded-in-places header applied; ~22 post-2025 items unchecked — verify only if cited |

### Tier 3 — `corrections.md`
All dead claims live there. Check it before citing ANY document written
before 08-07. Highlights: Gemma 4 exists (tied embeddings at 30.7B);
Sangraha "Verified" ≠ native; never sum Indic corpora; FineWeb-2 counts are
WORDS; tau3 doesn't exist; ⅓-synthetic ceiling is folklore; NCERT and
eGyanKosh are closed; the Sangraha Table 2 Urdu row fails reconciliation
with the shipped corpus (budget from our exact counts); two own-analysis
retractions logged (Urdu shard-bias diagnosis; "romanised ≤ native").

### Parked (`parked/`)
Pass-2 §2 (Indic OCR), §4 (anneal/staging), §5 (long-context), §6
(safety/PII), §7 (decontam infra), §8 (ASR) → S4–S6. Plus the three S5
experiment cards (below) and Compute-Optimal-Tokenization Appendix D.

---

## Findings digest — what we actually know now
Tags: **[T0]** measured · **[T1]** verified · **[T2]** unverified · **[OA]** own analysis

### Tokenizer / Q4
- Gemma 4 31B **ties embeddings**: 262K vocab costs vocab×H once =
  **1.409B = 3.52% of a 40B** at H=5376. [T0] The lecture's "tying is for
  small models" is a seeded-growth constraint, not general. [OA]
- **Gemma-4 fertility ≡ Gemma-3, exactly** — every language, every code set.
  Vocab strings 100% shared; 2.4% ID permutation explains weight
  incompatibility and nothing else. One table serves both generations. [T0]
- **Sarvam-30B tokenizer is a Gemma-3 derivative — proven**: 91.3% identical
  strings at **100.0% identical IDs**; ~22.8K entries replaced with Indic
  tokens (≈ Trillion-7B's 24.5K Korean budget [OA]). Sarvam-1 is the
  control: 50% shared strings, 0.0% same-ID. [T0]
- What the ~23K replacements bought, at **zero parameter cost** (replacement,
  not extension): Odia −59% (4.83→1.97), Punjabi −42%, Kannada −21%,
  Gujarati −19%, Telugu −18%, Malayalam −12%. Untouched: En, Hi, Bn, Ta,
  Mr, **Ur, As**. [T0]
- **Urdu is fine on a 262K Gemma base (1.490)**; the catastrophic 8.4 case
  is small Indic-only vocabs (Sarvam-1). [T0]
- **Assamese is the untouched gap** (2.815 everywhere) — the one marginal
  tokenizer contribution nobody has shipped. [T0/OA]
- Instructor Table 4: **independently replicated to ±0.01** on all shared
  rows (13 langs, own code, FLORES dev+devtest); the web-vs-FLORES gap is
  ≤7% on real Sangraha text. Status: in-house → replicated. [T0]
- Vocab-size ≠ everything: at equal budgets, Indic-trained beats general by
  ~2× (Sarvam-1@68K 2.30 vs Krutrim@70K 5.03 Brahmic mean). Training data
  dominates once size is adequate. [T1]

### Indic supply
- Sangraha ships an undocumented per-document **`type` = web/pdf/speech**
  tag → "web-only pool" is a filter, not an argument. [T0]
- Twelve-language planning numbers: **34.2B web-only (conservative) vs 48.1B
  full-Verified (optimistic)**; PDF = 26.4% with zero origin metadata;
  speech (the NPTEL/Mann-ki-Baat translation channel) ≈ 2.4% — immaterial.
  [T0/T1] Provenance risk concentrates where supply is thinnest (Assamese
  55.8% PDF, Urdu 49.2%). [T1]
- **FineWeb-2 rows (WORDS)**: Hindi 11.17B … **Assamese 98.0M** — but NOT
  additive with Sangraha (Hindi overlap ~46% [T2]); union math or ranges
  only. [T0/T2]
- **FineWeb-2's own filters removed the majority of Dravidian docs**:
  Telugu 73%, Malayalam 65%, Tamil 60% vs Hindi ~44% — the S3 filter-bias
  lecture, quantified on the flagship multilingual corpus; `_removed` bytes
  are published (Telugu 21.1 GB removed vs 14.4 GB kept). [T0]
- **Assamese: Tier-3 (excluded / synthetic-first) is robust at BOTH ends of
  the repetition question** — 129M web × even r=20 ≈ 2.6B, an order short.
  Two independent supply measurements agree. [T0/T1/OA]
- **Odia: planning band 2.6B (r=4) – 9.8B (r=15, unsupported at 40B)**;
  Tier-2 with a conditional path to Tier-1, resolved by the proxy
  experiment. [T1/OA]
- **Urdu resolved to Tier-1** [T0]: 1,932.7M web words exact × measured
  fertility 1.49 → ~2.9B tokens/pass, ~3 passes at the 8B target. The
  published Table 2 Urdu row fails reconciliation with the shipped corpus
  (web implied 0.95 — impossible; speech ~10× short); budget from our
  counts, not theirs — words-first denomination made the plan immune.
  Earlier "shard-0 sampling bias" diagnosis retracted: the full scan
  reproduces 0.95 exactly.
- **Reasoning supply is large; agentic is not** [T0]: OpenThoughts3 ≈ 18.0B
  tokens (median 17.3K/trace, left-skewed — the long band is supplied
  directly, the short band does not exist in the open supply) against a
  total open agentic supply of **667M tokens** (ToolBench 511.8M, Glaive
  121.8M, APIGen-MT 33.1M), only **634M licence-clean** — APIGen-MT and
  xlam-60k are CC-BY-NC. **27× less agentic than reasoning.**
- Romanised-Indic fertility, first measurement anywhere [T0]: cost
  anti-correlates with native-script coverage — Hindi +33% (2.11 vs 1.59),
  Odia −48%, crossover ≈ native fertility 3; Sarvam-1 corroborates from the
  opposite coverage profile. Hinglish is budgeted at a PREMIUM, not a
  discount. (Earlier "romanised ≤ native" generalization from Assamese n=1:
  retracted.)

### Repetition (arXiv:2605.12715, Tier 1)
- The hard ~4-epoch cap does NOT govern a scarce lane inside a mixture:
  fresh generic tokens "effectively regularize" and the optimum reaches
  15–20 — at ≤805M params, German/French/Swahili, as a loss-optimum. [T1]
- MAY NOT transfer the number to 40B: the optimum *decreases* with scale
  (optimal share collapses 9.5%→1.9% across their ladder). [T1]
- Their own cross-scale formula is weak: L_size test wR² **0.65** (German)
  against 0.95 for the fixed-size fit — a second reason the number doesn't
  travel upward. [T1]
- Following even the best law wastes **26% of tokens at the median** vs the
  oracle mixture (mean 34%, p90 76%). Budget for that if we run Eq. 6.1. [T1]
- **§4: broadening a quality filter beats repeating a narrow slice** —
  Q90-99 reaches loss 2.33 vs 2.80 for Q99-100 at 30B tokens; the narrow set
  tolerates only h≤0.1 before overfitting, the broad one h≤0.4. [T1]
  This is the sharpest attack on our web-only Indic plan. NOT a flip: their
  axis is a classifier score, ours is provenance (translated vs native),
  which degrades differently. Logged as an open trade in the report's
  objections table. [OA]
- S5 experiment card #2: fit their repetition law on our proxy ladder with
  real Odia + production tokenizer, solve Eq. 6.1 for optimal r. Their own
  endorsed procedure. [OA]

### Legal / India-first
- **ANI v. OpenAI: interim injunction REFUSED 24 Jul 2026** (2026 DHC 5900);
  prima facie, training storage falls under Copyright Act §52(1)(a). Interim
  only; suit continues; quotes secondary — verify primary. [T2→verify]
- DPDP §3(c)(ii): publicly-available personal data carved out. [T2]
- Clean spine: **GODL-India** (commercial OK), PIB, §52(1)(q) legal texts,
  1TB eCourts dump. Closed: NCERT, eGyanKosh, news media. [T2, terms quoted]
- Three confirmed empties (citable gaps): **no India-centric preference
  dataset · no Indic RLVR bank · no Hinglish/code-mixed benchmark** (the
  third pairs with our romanised measurement). [T2, documented searches]

### Benchmarks
- SWE-bench Verified retired Feb 2026 (59.4% flawed tests, OpenAI's own
  audit) → LiveCodeBench + SWE-bench Pro. tau3 doesn't exist; tau2 current.
  BFCL v4 Apr 2026. ParamBench = 17,275 Hindi MCQs (v2). MILU = the
  worldview instrument; IndicMMLU-Pro is MT-translated (tests translation,
  not worldview [OA]). Our fertility benchmark doubles as a tokenizer-freeze
  regression test. [T1/T2/T0]

### S5 cards (parked, spend where graded)
1. Proxy-rank validity: half the "1B" is embedding table; known-sign
   interventions at 1B/3B, check rank transfer (Magic Correlations = weak
   supporting precedent).
2. Repetition-law fit for Odia (above).
3. OPUS golden-proxy split A/B contamination test.

---

## Open actions
1. 🚢 **Publish** — `[repo link]` in `index.html`, own-voice read, Netlify
   Drop, submit.
2. 📖 arXiv:2605.12715 §22 / §19.5 / §19.6 — **via the PDF**; the HTML
   render truncates before the appendices (two attempts). Append to its
   Tier-1 file.
3. 🔍 MixMinMatch Table 1/2 — confirm the Hindi 41.5% and the pairwise
   overlap figures before either enters a report.
4. 🔍 Primary ANI order (2026 DHC 5900) — read it before quoting.
5. ➡️ **S4**: the dataset is already chosen (one Sangraha shard, 10–100M
   range); the defect list is already measured (joiners, three code
   collisions, the unclassified PDF bucket, romanised handling); the
   "right statistics" are the ones these scripts already compute.

---

## Conventions
- One file per source in `verified/`; header → licence box → receipts →
  dated notes; append-only below the line.
- Every figure everywhere tags: [T0]/[T1]/[T2]/[OA]. NOT FOUND stays NOT
  FOUND.
- Scripts run from `measurements/`; outputs commit next to scripts; a number
  without its generator decays into a claim.
- Never trust a language code from a path (`ori`/`ory`, `nep`/`npi`, FLORES
  `ory_` — three collisions found), in memory of V4's Telugu bug.
