# Research Pass 2 — Real-Run Evidence (web scale, OCR, legal, safety, decontam)

**TIER: 2 (unverified).** Research-tool output dated 2026-08-06. Same rule as
Pass 1: promote row-by-row after spot-checks, never wholesale.

**VERIFY BEFORE CITING (load-bearing):**
- **MixMinMatch (arXiv 2512.18834)** — the 41.5% Hindi overlap number anchors
  the entire Indic supply ledger. Single source, [POST-2025]. Confirm the paper
  and Table 2 before it enters the report.
- Surya 2 / LightOnOCR figures (arXiv 2606.29378) — [POST-2025].
- Dolma 3 / OLMo 3 recipe figures — partly from secondary summaries.

**ROUTING:** §1 and §3 feed S3 NOW (M1 ledger, M4 sourcing, legal posture).
§2, §4–§8 are PARKED — S4 (OCR, safety, PII), S5 (anneal, staging,
long-context), S6 (decontamination infra). Pointer sentences only in the S3
report.

---

## §1 GENERAL WEB AT SCALE — [S3-NOW]

### The corpora
| Corpus | Size | Dedup | Note |
|---|---|---|---|
| FineWeb v1 | **>18.5T tokens** (grew from 15T), English, 96 dumps to Apr 2024 | MinHash per-snapshot | ODC-By |
| FineWeb-2 | **3.339T WORDS** (not tokens!), 1,868 lang-script pairs, 5.02B docs | MinHash **global per language** | ODC-By |
| FinePDFs [POST-2025] | ~3T tokens, 475M docs, 1,733 langs (English 1.1T) | exact + MinHash | Docling + RolmOCR extraction |
| DCLM | 240T pool → baseline ~3.8–4T | sharded approximate only | fastText top ~10% |
| Nemotron-CC | 6.3T (4.4T deduped real + 1.9T synthetic) | global fuzzy | v2 adds 2.5T |
| Dolma v1.7 | ~3T | Bloom exact | ODC-BY |
| RedPajama-v2 | ~30T RAW, not pre-deduped | signals shipped, user applies | |
| TxT360 | **~5T unique** → 15T+ via upsampling | Bloom + MinHash GLOBAL across 99 CC + 14 curated | closest thing to a published deduped union |

### THE OVERLAP FINDING — never sum corpora
**MixMinMatch** (Alrashed & Orabona, KAUST, arXiv 2512.18834v2, 29 Jan 2026):
first published cross-corpus overlap measurement covering Hindi (C4, CulturaX,
HPLT 2.0, FinePDFs, FineWeb-2, Sangraha; Llama-3.2 tokenizer).

- Hindi pairwise overlap after quality filtering: Sangraha-U→CulturaX **81%**;
  CulturaX→Sangraha-U **62%**; FineWeb-2→Sangraha-U **46%**;
  FineWeb-2→CulturaX **43%**.
- **Sangraha-Verified overlaps ≤11% with all web corpora** — it is the most
  ADDITIVE Hindi source. (Independent support for planning around it.)
- Union arithmetic (Table 2): 130.3B quality-filtered Hindi tokens →
  **76.2B after joint MinHash (−41.5%)** → 27.1B present in ≥2 sources.
- Consequence for the ledger: naively adding CulturaX + Sangraha + FineWeb-2 +
  HPLT double-counts ~40% of the Hindi budget. Report the deduplicated union
  or report a range — never the sum.

### Is 10–30T unique reachable from open sources?
Epoch AI (verbatim): effective stock ≈300T tokens, exhausted 2026–2032, median
2028. Largest single deduped English corpora: FineWeb >18.5T, TxT360 ~5T
unique, Nemotron 4.4T, DCLM ~3.8T. **A published deduplicated UNION across all
major English corpora does not exist.** Supportable claim: 10–15T unique
English from one well-built corpus; 30T unique NOT demonstrated from open
English web alone — reaching it stacks PDFs + code + multilingual + synthetic.

### FineWeb-2 Indic supply — NEW LEDGER ROWS (WORDS, not tokens)
| Language | Words | Docs | Disk |
|---|---|---|---|
| Hindi | 11.17B | 22.10M | 31.92 GB |
| Bengali | 6.15B | 15.19M | 22.25 GB |
| Urdu | 2.73B | 4.81M | 6.40 GB |
| Tamil | 1.94B | 5.53M | 8.79 GB |
| Marathi | 1.54B | 3.91M | 5.85 GB |
| Malayalam | 1.05B | 3.32M | 5.51 GB |
| Gujarati | 0.93B | 2.13M | 3.11 GB |
| Telugu | 0.89B | 1.96M | 3.68 GB |
| Kannada | 0.75B | 2.39M | 3.28 GB |
| Punjabi | 0.52B | 0.94M | 1.47 GB |
| Odia | 0.33B | 1.30M | 1.28 GB |
| Assamese | NOT FOUND (~270K docs) | | |

CAUTION for the ledger: these are NOT additive with Sangraha — 46% of
FineWeb-2 Hindi overlaps Sangraha-U (above). Word-denominated, which suits our
byte/word-first ledger. A per-language `_removed` subset exists (sizes
unpublished) — recoverable-Indic question, work queue.

### Processing cost datapoints
Bloom-filter global dedup over 1.4T tokens = **1.5TB RAM + 933 CPU-hours**.
FineWeb-Edu classifier over 15T tokens = **6K H100-hours**. End-to-end dollar
figures for the big pipelines: NOT FOUND.

---

## §3 LEGAL, INDIA — [S3-NOW]
- ANI v. OpenAI: as in Pass 1 (interim injunction refused 24 Jul 2026;
  §52(1)(a) prima facie covers training; main suit pending).
- **DPDP Act §3(c)(ii): the Act does not apply to personal data made publicly
  available by the data principal** — broader carve-out than GDPR. Scraping
  NON-public personal data is covered; penalties to ₹250 crore; Rules pending.
- GODL-India: commercial derivatives OK with attribution (clean spine for
  government data). Judgments/statutes sit under EdictGov-India.
- Sarvam/Krutrim/BharatGen: no public legal-basis statement located from any.

---

## §2 INDIC OCR — [PARKED → S4]
Surya 2: 87.2% overall pass across 91 langs; Sinhala CER 8.84 (best open
baseline). LightOnOCR-2-1B fine-tuned: Sinhala CER **1.05%** — near-solved
when fine-tuned. Tesseract v5: CER 10.69. Sanskrit post-OCR correction exists
(ByT5). At-scale Indic book-OCR yield numbers (BharatGen, NDL): NOT FOUND.
Cost per page: NOT FOUND. Read: the 26.4% PDF bucket is plausibly rescuable
with current OCR, but nobody has published the yield.

## §4 ANNEAL / STAGED TRAINING — [PARKED → S5]
Dolmino-Mix-1124: **843B pool** → 50/100/300B mixes, each 50% HQ web + 50%
domain (math, academic, instruction). OLMo 2: stage 1 = 3.9T (90–95% of
budget); 7B total 4.05T; 13B 5.6T. OLMo 3: 5.5–6T pretrain (config vs README
vs paper conflict, from a 9T pool) → 100B midtrain → 100B long-context;
microanneal 5B+5B vs 10B-web baseline. FineWeb-Edu: 1.3T at score≥3; 5.4T at
score≥2. Nemotron Math-4+: 52.32B. These are the published anneal-grade
shelves.

## §5 LONG-CONTEXT — [PARKED → S5]
Gutenberg SPGC: 55,905 books, >3B word-tokens. FinePDFs: PDFs ~2× web length.
Books3: litigated, unusable. Dolma 3 Longmino: 50B mix from 600B pool,
8K→65K, GZIP-compressibility filter (drop top/bottom 20%). **Indic
long-document corpus: NOT FOUND — essentially none exists.** (Indian judgments
are the obvious raw material; nobody has packaged them.)

## §6 SAFETY / PII AT INDIC SCALE — [PARKED → S4]
Hinglish toxicity: small fragmented datasets (HEOT 3,189 tweets), ~70–84%
accuracy classifiers; **no production corpus-scale Indic toxicity classifier
published**. NER for PII: Naamapadam 400K+ sentences, IndicNER F1>80 for 7/9
languages (CC0/MIT) — usable. **Aadhaar/PAN/IFSC/Indian-phone regex resource
for corpus cleaning: NOT FOUND** — we'd be writing the first one. Toxicity
audit of Sangraha/IndicCorp: NOT FOUND.

## §7 DECONTAMINATION — [PARKED → S4/S6]
Published protocols with parameters: OLMo 3 `decon` (n-gram stride +
cluster-expansion), Apertus (8-gram + Ratcliff-Obershelp, handles TRANSLATED
contamination — relevant for Indic), NeMo Curator (8–13-gram), Tülu
(Elasticsearch 5-gram), lm-sys llm-decontaminator (found 8–18% HumanEval
overlap in RedPajama/StarCoder). Critique [POST-2025]: semantic duplicates for
**76% of CodeForces and 100% of MBPP** found in OLMo 3's corpus by embedding
search — n-gram decontam alone is insufficient. Canary practice: BIG-bench
GUID precedent; no maintained public methodology.

## §8 ASR EXPANSION — [PARKED]
IndicWhisper: best WER on 39/59 benchmarks; 10.7K training hours; MIT.
IndicConformer: all 22 official languages. AI4Bharat: 300K hrs raw / 6K
transcribed / 6.4K mined pairs. Cost per hour: NOT FOUND. Legal status of
training on ASR'd YouTube/broadcast: NOT FOUND.

---

## WORK QUEUE
FineWeb-2 language-distribution CSV (exact Assamese row) · FineWeb-2
`_removed` per-language sizes · Vistaar per-language WER table · Dolma 3 HF
reconstruction · MixMinMatch HinMix corpus (HF AdaMLLab/mixminmatch) ·
FinePDFs Indic slices · Nemotron-CC-v2.1 multilingual check · GODL/EdictGov
exact clause text.

## CONFLICTS LOGGED
FineWeb-2 "3T tokens" (third-party) vs **3.339T WORDS** (official) — never
conflate · Dolma 3 Mix 5.5T / 5.9T / 6T across sources · DCLM MMLU 63%@2T vs
64%@2.6T · FinePDFs ~3T approximate across variants.
