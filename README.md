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

Last updated: **2026-08-07**

---

## Ledger

### Tier 0 — measurements (`measurements/`)

| Artifact | Date | What it established | Status |
|---|---|---|---|
| `sangraha_analysis_output/` | 08-05 | `type` field = per-doc web/pdf/speech tag (undocumented); per-language web-only supply, 12 langs; fertility on real web text reproduces instructor Table 4 within 7%; Sarvam-1 Urdu 8.22 t/w | ✅ (Urdu supply cell invalid — see full scan) |
| `sangraha_analysis_output/romanised_vs_native.csv` | 08-05 | Romanised vs native fertility, 12 langs (Assamese: romanised cheaper for both tokenizers). No published equivalent exists. | ✅ · summary report pending |
| Assamese full 3-shard count | 08-05 | web 47.6% / pdf 52.1% / speech 0.2% by BYTES; rows-vs-bytes trap measured at 2.7× | ✅ |
| `gemma_spec_output/` | 08-06 | Gemma 4 31B: hidden **5376**, **tie_word_embeddings=True**, embed+head **1.409B = 3.52% of 40B**; raw configs saved | ✅ |
| `fertility_output/` | 08-07 | Full FLORES dev+devtest grid, 13 langs × 4 tokenizers; code/math tokens/char; vocab-overlap matrix | ✅ |
| `fineweb2_output/` | 08-07 | Official per-language words/docs/bytes incl. **Assamese 98.0M words**; `_removed` sizes (they ARE published); Dravidian removal rates | ✅ |
| `token_counts_output/` | — | Agentic + reasoning lane tokens (xlam, APIGen-MT, ToolBench, Glaive, OpenThoughts3) | ⏳ running |
| `full_scan_output/urd/` | — | Exact Urdu counts, no extrapolation, sanity gate vs Table 2 | ⏳ overnight |
| `requirements.lock.txt` | 08-07 | Environment pin for all Tier-0 numbers | ✅ |

Scripts (all in `measurements/scripts/`, run from `measurements/`):
`sangraha_analysis.py` · `gemma_spec.py` · `fertility_benchmark.py` (v3) ·
`sangraha_full_scan.py` · `workqueue_token_counter.py` ·
`fineweb2_langdist.py` · `romanised_report.py`

### Tier 1 — verified sources (`verified/`)

| File | Status |
|---|---|
| `arxiv-2605.12715-mixture-repetition.md` | ✅ filed · **open: read §22 / §19.5 / §19.6 on arXiv, append** |
| BrahmicTokenizer-131K paper (arXiv:2605.29379) — full Table 4 + Table 11 + provenance note (author = course instructor, single-author, in-house) | 📄 TO FILE (receipts in chat log) |
| Sangraha / IndicLLMSuite (arXiv:2403.06350) — Table 1 semantics, Table 2 web/pdf/speech, Verified ≠ native, licence composition | 📄 TO FILE |
| Trillion-7B (arXiv:2504.15431) — Korean-token ablation; shipped 5–16× own optimum for inference/context | 📄 TO FILE |
| Magic Correlations (arXiv:2602.11217, GDM) — sign-flip 240M→1B; weak design caveats (3 x-values, aliased confounds, appendix finding) | 📄 TO FILE |
| Gemma 4 release facts (Apr 2026; 31B dense 30.7B; 262,144; Apache 2.0) | 📄 TO FILE |
| IndicCorp v2 = 24.023B (ACL Fig. 2) · Nemotron-CC-Math 133B · Nemotron-CC-Code 427.9B | 📄 TO FILE |
| SWE-bench Verified retirement (Feb 2026, 59.4% flawed tests) | 📄 TO FILE |

### Tier 2 — unverified (`unverified/`)

| File | Notes |
|---|---|
| `2026-08-06_pass1_assignment-gaps.md` | ✅ filed · verify-first: ANI primary order; OLMo 3 recipe |
| `2026-08-06_pass2_real-run.md` | ✅ filed · §1,§3 feed S3; §2,4–8 parked · **verify-first: MixMinMatch (arXiv:2512.18834) — the 41.5% overlap number is load-bearing** |
| original deep-research brief | superseded-in-places header applied; 22 post-2025 items remain unchecked — verify only if cited |

### Tier 3 — `corrections.md`
All dead claims live there. Check it before citing ANY document written
before 08-07. Highlights: Gemma 4 exists (tied embeddings at 30.7B);
Sangraha "Verified" ≠ native; never sum Indic corpora; FineWeb-2 counts are
WORDS; tau3 doesn't exist; ⅓-synthetic ceiling is folklore; NCERT and
eGyanKosh are closed; Urdu supply estimate invalid (fertility numbers stand).

### Parked (`parked/`)
Pass-2 §2 (Indic OCR), §4 (anneal/staging), §5 (long-context), §6
(safety/PII), §7 (decontam infra), §8 (ASR) → S4–S6. Plus the two S5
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
  rows (13 langs, own code, FLORES dev+devtest); his web-vs-FLORES gap ≤7%
  measured on real Sangraha text. Status: in-house → replicated. [T0]
- Vocab-size ≠ everything: at equal budgets, Indic-trained beats general by
  ~2× (Sarvam-1@68K 2.30 vs Krutrim@70K 5.03 Brahmic mean). Training data
  dominates once size is adequate. [T1-pending, from Table 4]

### Indic supply
- Sangraha ships an undocumented per-document **`type` = web/pdf/speech**
  tag → "web-only pool" is a filter, not an argument. [T0]
- Twelve-language planning numbers: **34.2B web-only (conservative) vs 48.1B
  full-Verified (optimistic)**; PDF = 26.4% with zero origin metadata;
  speech (the NPTEL/Mann-ki-Baat translation channel) ≈ 2.4% — immaterial.
  [T0/T1] Provenance risk concentrates where supply is thinnest (Assamese
  55.8% PDF, Urdu 49.2%). [T1]
- **FineWeb-2 rows (WORDS)**: Hindi 11.17B … **Assamese 98.0M** — but NOT
  additive with Sangraha (Hindi overlap ~46% [T2-MixMinMatch]); union math
  or ranges only. [T0/T2]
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
- Romanised ≤ native fertility (Assamese measured; 12-lang summary pending)
  — romanised Indic, how people actually type, is not a fertility problem;
  no published measurement exists anywhere. [T0]

### Repetition (arXiv:2605.12715, Tier 1)
- The hard ~4-epoch cap does NOT govern a scarce lane inside a mixture:
  fresh generic tokens "effectively regularize" and the optimum reaches
  15–20 — at ≤805M params, German/French/Swahili, as a loss-optimum. [T1]
- MAY NOT transfer the number to 40B: optimum *decreases* with scale
  (optimal share collapses 9.5%→1.9% across their ladder). [T1]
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
- SWE-bench Verified retired Feb 2026 (59.4% flawed tests) → LiveCodeBench +
  SWE-bench Pro. tau3 doesn't exist; tau2 current. BFCL v4 Apr 2026.
  ParamBench = 17,275 Hindi MCQs (v2). MILU = the worldview instrument;
  IndicMMLU-Pro is MT-translated (tests translation, not worldview [OA]).
  Fertility benchmark doubles as a tokenizer-freeze regression test. [T2/T0]

### S5 cards (parked, spend where graded)
1. Proxy-rank validity: half the "1B" is embedding table; known-sign
   interventions at 1B/3B, check rank transfer (Magic Correlations = weak
   supporting precedent).
2. Repetition-law fit for Odia (above).
3. OPUS golden-proxy split A/B contamination test.

---

## Open actions
1. ⏳ Collect: `workqueue_token_counter.py` output · Urdu full scan (gate
   must land 1.3–2.79) · `romanised_report.py` off existing CSV.
2. 📖 Read arXiv:2605.12715 §22/§19.5/§19.6 → append to its Tier-1 file.
3. 🔍 Verify MixMinMatch (arXiv:2512.18834) — 41.5% is load-bearing.
4. 🔍 Pull the primary ANI order (2026 DHC 5900) before quoting.
5. 📄 File the seven pending `verified/` sources from the chat receipts.
6. Then: **M1 supply ledger → M2/M3 calls → write** (milestone map). No new
   research opens before a draft exists.

## Conventions
- One file per source in `verified/`; header → licence box → receipts →
  dated notes; append-only below the line.
- Every figure everywhere tags: [T0]/[T1]/[T2]/[OA]. NOT FOUND stays NOT
  FOUND.
- Scripts run from `measurements/`; outputs commit next to scripts; a number
  without its generator decays into a claim.
- Blocked in memory of V4's Telugu bug: never trust a language code from a
  path (`ori`/`ory`, `nep`/`npi`, FLORES `ory_` — three collisions found).

# 1. Gemma 4/3 config + tokenizer smoke test        (~1 min)
python scripts/gemma_spec.py

# 2. FLORES fertility benchmark + vocab overlap     (~10-30 min)
python scripts/fertility_benchmark.py

# 3. FineWeb-2 language distribution                (~1 min)
python scripts/fineweb2_langdist.py

# 4. Sangraha per-language analysis                 (~10 GB down, 1-2 hrs)
python scripts/sangraha_analysis.py
#    subset instead:  python scripts/sangraha_analysis.py --langs asm ori urd
#    halve downloads: add --skip-romanised

# 5. Romanised summary — NEEDS step 4's output      (seconds)
python scripts/romanised_report.py

# 6. Work-queue token counts                        (~few GB; xlam is gated)
python scripts/workqueue_token_counter.py

# 7. Urdu full scan — exact, no extrapolation       (~25-30 GB transfer; overnight)
python scripts/sangraha_full_scan.py --lang urd
#    quick smoke test first: add --max-shards 2