# Research Pass 1 — Assignment Gaps (India-first supply, post-training, benchmarks)

**TIER: 2 (unverified).** Research-tool output dated 2026-08-06. Individual rows
carry primary URLs and verbatim quotes, but nothing here is promoted to
verified/ until spot-checked. Promote row-by-row, never the whole file.

**VERIFY BEFORE CITING (load-bearing items):**
- ANI v. OpenAI order text — all quotes below are via LiveLaw/ThePrint/Business
  Standard secondary coverage. Pull the actual 2026 DHC 5900 order before any
  quote enters the report.
- OLMo 3 recipe numbers — sourced from Substack/Medium summaries, not the paper.
- Everything tagged [POST-2025].

**ROUTING:** §1 → M1 ledger (new "India-centric English" row-group) + M4 sourcing.
§2 → M4 post-training/RL. §3 → M1 ledger rows. §4 → M6 benchmark table.
§5 → M2 Tier-3 synthetic design.

---

## §1 INDIA-FIRST CONTENT SUPPLY

### ✅ CLEAN to train on (including commercial release)

| Source | What | Terms | URL |
|---|---|---|---|
| data.gov.in | National open-data catalog | **GODL-India** (gazette 13 Feb 2017): worldwide, royalty-free, commercial + non-commercial, derivatives allowed; attribution required; EXCLUDES personal data, logos, RTI §8-exempt material | data.gov.in Gazette PDF |
| PIB press releases | Govt press archive | "may be reproduced free of charge… no prior approval"; acknowledge source; exclude embedded third-party material | pib.gov.in copyright policy (upd. 05 Aug 2026) |
| Gazette, statutes, court judgments | Official legal texts | Copyright Act §52(1)(q): Gazette matter, Acts (if published with commentary), committee reports, judgments = not infringement | indiacode.nic.in |
| eCourts HC dump (Open Justice India) | 25 High Courts, 1950–2025, **~1 TB**, quarterly updates | Judicial texts under §52(1)(q) | openjustice-in.github.io [third-party] |

### ⚠️ CONDITIONAL

| Source | Catch |
|---|---|
| Indian Kanoon | 30M+ judgments; underlying text clean (§52(1)(q)) but access via IK site/API is governed by IK ToS (paid API) |
| NyayaAnumana | 2,282,137 court proceedings to Apr 2024; research packaging | 
| ILDC-multi | 34,816 SC judgments; **dataset licence non-commercial** even though texts are clean |
| Shodhganga | 830+ universities' theses; **CC BY-NC 4.0** default — NC bars a commercial model |

### ❌ CLOSED (do not plan on these)

| Source | Why |
|---|---|
| **NCERT / ePathshala** | All rights reserved; explicitly bars adapt/translate/summarize/derive without written permission; enforcement notice Apr 2024. The obvious "textbook" source is legally shut. |
| **IGNOU eGyanKosh** | Portal asserts "all rights reserved by IGNOU" — the CC-BY-NC-SA assumption in our prompt was WRONG. Correction logged. |
| Indian news media | No major outlet permits training. Dominant signal is litigation (see ANI below). |

### The ANI v. OpenAI ruling — the legal ground moved
Delhi HC, CS(COMM) 1028/2024, neutral cite **2026 DHC 5900**. Justice Amit
Bansal, **135-page order, 24 July 2026**, after 32 hearings: **interim
injunction REFUSED**. Prima facie holding (via LiveLaw): storing works for LLM
training *"falls under Section 52(1)(a) of the Copyright Act and therefore does
not amount to infringement"*; outputs also not infringing (not substantially
similar); court noted per-source licensing would make LLM development
"economically unviable." DNPA + publisher bodies intervened for ANI.
**Interim + prima facie only — main suit pending.** [third-party quotes;
verify against primary order]

### NOT FOUND (findings, citable as gaps)
- No corpus isolates "Indian English" as a labelled slice with a size.
  CommonCrawl .in-domain slice size: not published.
- MILU's source base (for worldview data leads): >150K MCQs from 40+
  national/state exams, 11 languages, 8 domains — it's an EVAL, not training
  supply, but its source list is the map of where worldview content lives.

### What Indian LLM efforts disclosed about sourcing
- **Sarvam**: corpus Sarvam-2T (~2T Indic + 2T English); vocab 68,096 (4,096
  reserved); 1,024 H100 × 5 days. No named news sources.
- **Krutrim**: explicitly lists "news articles" among sources → legal exposure;
  no licensing disclosed.
- **Project Indus**: most transparent — news portals, Wikipedia, CommonCrawl,
  Mann Ki Baat, part of The Pile; 10B Hindi+dialect tokens; 150K crowd samples.
- **BharatGen PARAM-1**: pretraining provenance NOT FOUND.

---

## §2 POST-TRAINING AND ALIGNMENT SUPPLY

### 2a Indic instruction data
| Dataset | Size | Notes | Licence |
|---|---|---|---|
| **IndicAlign** (IndicLLMSuite) | **~74.7M pairs** (abstract says 74.8M) | Instruct + Toxic (123K safety pairs); 22 languages; synthetic conversations grounded on Indian Wikipedia/WikiHow via Llama2/Mixtral; deliberately no GPT-4 data | CC-BY-4.0 |
| Airavata / indic-instruct-data-v0.1 | collection | Hindi; Anudesh, wikiHow, Flan, Dolly, HHH, OpenAssistant | llama2 (model) |
| Aya Dataset | 204K human pairs, 65 langs | Indic present, not isolated | Apache-2.0 |
| Aya Collection | 513M instances, 101 langs | templated + NLLB-translated; Indic filterable | Apache-2.0 |

### 2b Agentic — split by our criterion
Criterion: multi-step = ≥2 sequenced calls where later calls depend on returned
observations, and/or failure-recovery turns.

**Single-turn function-calling:** xlam-function-calling-60k (60,000;
**cc-by-nc** — licence problem for a released model), Gorilla/APIBench (16,450
pairs), Glaive v2 (Apache).

**Genuine multi-step:** APIGen-MT-5k (5,000 trajectories, human-verified,
**cc-by-nc**), ToolBench G2/G3 (16,464 APIs; ~126K+ paths; mirror shows
189,404 rows / 541 MB; Apache-2.0), API-Bank (1,888 dialogues), ToolAlpaca
(3,938 instances).

**Tokens published for NONE of these** → work queue. **Unconfirmed this pass:**
AgentInstruct, Hermes-FC, AgentTrove, NNetNav-Live, Open-AgentRL.

### 2c Preference
UltraFeedback (63,967 prompts / 256K responses, MIT); HelpSteer2 (10K×2);
HelpSteer2-Pref (9,125); HelpSteer3 (40,476; multilingual 19.9%, Indic not
isolated). **India-centric or Indic-language preference data: NOT FOUND.
Confirmed empty — a citable finding.**

### 2d RLVR banks
NuminaMath-1.5 (896,215), its RL-Verifiable subset (131,063 numeric-answer),
DeepScaleR (**40,315** exact), DeepMath-103K, Skywork-OR1 (105K math + 14,112
code), Multi-Subject-RLVR (638K), II-Thought (342K). All open, all
English-centric. **Indian-language RLVR banks: NOT FOUND. Second confirmed
empty.**

---

## §3 REASONING / MATH / CODE COUNTS
- OpenThoughts3-1.2M: 850K math / 250K code / 100K science samples; **tokens
  NOT PUBLISHED** → count locally.
- **Nemotron-CC-Math-v1: 133B tokens CONFIRMED.**
- **Nemotron-CC-Code-v1: 427.9B CONFIRMED** (matches the 428B claim).
- Nemotron-CC-v2: 6.6T base; v2.1 adds 2.5T English web.
- MathPile / AMPS / proof corpora: still NOT FOUND (budget exhausted).
- **OLMo 3: released 15 Dec 2025**; 7B + 32B; full data+recipe disclosure;
  microanneal = 5B target + 5B web vs 10B-web baseline; Dolmino 100B midtrain;
  Dolma 3 ≈ 6T from 9T pool. [recipe figures via secondary summaries — verify]

---

## §4 BENCHMARKS — CONFIRM / KILL
| Benchmark | Verdict |
|---|---|
| Terminal-Bench | ✅ v2.0 documented (89 tasks, Docker/Terminus-2); "2.1" = incremental leaderboard entry |
| tau2-bench | ✅ airline 50 / retail 114 / telecom 114 |
| **tau3** | ❌ NOT FOUND — does not appear to exist. Don't cite. |
| BFCL v4 | ✅ Apr 2026 release; multi-hop web-search, agent memory, format sensitivity |
| ParamBench | ✅ **17,275 Hindi MCQs, 21 subjects** (v2; ignore stale 11.5K abstract) |
| NVIDIA Hindi suite | ✅ IFEval-Hi, MT-Bench-Hi, GSM8K-Hi, ChatRAG-Hi, BFCL-Hi; CC-BY-4.0, on HF |
| IndicMMLU-Pro | ✅ 9 languages — but NOTE [own analysis]: it is MT-translated MMLU-Pro (IndicTrans2 + back-translation QA), so it tests translated knowledge, not India-centric worldview. MILU stays the worldview instrument. |
| Hinglish / code-mixed benchmark | ❌ NOT FOUND as a standard reasoning/instruction benchmark. **Third confirmed empty — pairs with our romanised fertility measurement.** |
| Llama 4 | Blog only; **no official technical report; vocab NOT officially stated**; Maverick 17B active / 400B total; 200 languages |
| Qwen 3.5/3.6, DeepSeek V3.2 | Official specs NOT FOUND |

---

## §5 SYNTHETIC INDIC
- Quantified translationese/cultural-flattening study for Indic: NOT FOUND.
  Closest: IndicMMLU-Pro and NVIDIA-Hindi both state direct MT "fails to
  capture crucial linguistic and cultural nuances" — which is their stated
  reason for human QA gates.
- Published pipelines: Sangraha Synthetic (settled), IndicAlign's grounded
  conversations (Llama2/Mixtral on Indian Wikipedia/WikiHow), Sarvam's
  synthetic pipelines (methods vague), Krutrim (details thin).
- Quantified back-translation gains for Indic PRETRAINING: NOT FOUND.

---

## WORK QUEUE (downloadable, uncounted — script pattern applies)
xlam-60k · APIGen-MT-5k · ToolBench mirror · Glaive v2 · OpenThoughts 1/2/3 ·
IndicAlign · Aya (Indic slice) · NuminaMath/DeepMath/Skywork/DeepScaleR ·
ParamBench + NVIDIA-Hi sets · eCourts 1TB dump.

## CONFLICTS LOGGED
IndicAlign 74.7 vs 74.8M (rounding) · MILU >150K collected vs ~80K test split
(use paper) · ParamBench v2 17,275 vs stale 11.5K · DeepScaleR 40,315 exact ·
eGyanKosh NOT CC (correction, not gap).
