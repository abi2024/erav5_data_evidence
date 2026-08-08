# arXiv:2605.12715 — Scaling Laws for Mixture Pretraining Under Data Constraints

```
path:      verified/arxiv-2605.12715-mixture-repetition.md
tier:      1 (VERIFIED — first fully promoted source)
promoted:  2026-08-07
source:    https://arxiv.org/abs/2605.12715
           v1 12 May 2026 · v2 15 May 2026 (substantively identical)
authors:   Sedova, Seto, Schluter, Ablin (Apple / ITU)
method:    direct retrieval of v1+v2 HTML; verbatim-quote-or-NOT-RETRIEVED
           protocol; section numbers follow the paper's own numbering
rule:      append-only. Never edit a quote; add dated notes below the line.
```

**OPEN ACTION (the one thing left):** §22 "Limitations", §19.5 (size-extrapolation
limitations) and §19.6 (French/Swahili size extrapolation) exist in the ToC of
both versions but were NOT RETRIEVED verbatim. Read them directly on arXiv
before the S3 report cites this paper, and append what they say here.

---

## What this file licenses you to say (and not say)

**MAY cite:**
1. In mixture pretraining, a scarce target lane tolerates far more repetition
   than the single-source ~4-epoch rule — optimal reuse "reaching up to 15–20
   depending on model size and dataset size" (§4), demonstrated across >2,000
   runs at 101M–805M non-embedding params.
2. The mechanism, verbatim: the generic domain "provides a continuous supply
   of fresh tokens that effectively regularizes training" (§4); formalized as
   the never-saturating (1−h)·D_total term in D_eff (§5).
3. The reconciliation with Muennighoff et al. 2023: their ~4-epoch ceiling
   "applies to single-source training where all tokens are repeated" (§1) —
   a structurally different regime from a small repeated lane in a mixture.
4. Optimal repetition DECREASES with model size, and the optimal target share
   collapses with scale ("from 9.5% (101M) to 1.9% (539M) for the 50M
   dataset", §4).

**MAY NOT cite this paper for:**
- Fixing 15–20 epochs at 40B scale (50× beyond their largest model, in the
  direction their own trend says the optimum falls).
- Any Brahmic-script or Indic language (tested: German, French, Swahili only).
- A downstream-metric guarantee (the 15–20 is a loss-optimum; downstream
  checked only for German, only at best-loss checkpoints, §21).

**Ledger consequence (own analysis):** Odia 653M web tokens → planning band
2.6B (r=4, conservative) to 9.8B (r=15, unsupported at scale); Tier-2 with a
conditional path to Tier-1, resolved by experiment. Assamese exclusion is
robust at BOTH ends of the band. S5 experiment card: fit the paper's
repetition-aware law on a proxy ladder with our Odia corpus and production
tokenizer, solve Eq. 6.1 for optimal r at target scale — the paper's own
endorsed procedure (§6).

**Cross-ref:** corrections.md entry 2026-08-07 (supersedes the earlier
"16-epoch repetition paper" misattribution from the first research brief).

---
---

# THE VERIFICATION DOSSIER (as received, 2026-08-07)

**Scope note:** All quotations below are taken from the arXiv HTML renders of
v1 (arXiv:2605.12715v1 [cs.LG] 12 May 2026) and v2 (arXiv:2605.12715v2
[cs.LG] 15 May 2026), fetched directly. Section numbers follow the paper's
own numbering. Where appendix text could not be recovered verbatim from the
primary source, it says "NOT RETRIEVED" and is flagged explicitly rather than
paraphrased or reconstructed. v1 and v2 are substantively identical on every
point relevant to these seven questions (v2 adds an "ITU" affiliation line,
corresponding-author metadata, and switches citation formatting; technical
content, numbers, equations, and section structure are unchanged).

## TL;DR
- The paper's 15–20× figure is the **optimal number of repetitions of a
  scarce target corpus that is mixed sample-level into a two-source mixture
  alongside unlimited generic (mostly English web) data** — not repetition of
  a whole diverse corpus. It is demonstrated only at **101M–805M-parameter
  GPT-2-style models**, measured on **validation/test loss of the target
  distribution**, primarily in a **German-in-English bilingual** setup.
- Quoting the primary source: "scarce target corpora can be reused 15–20
  times, with the optimal number of repetitions depending on the target data
  size, compute budget, and model scale" (Abstract), and optimal r "reaching
  up to 15–20 depending on model size and dataset size" (§4).
- As the paper itself scopes it, the figure **does not directly support**
  planning a fixed ~15–20 epochs over a 653M-token Odia lane at a small fixed
  share in a ~40B-parameter model: the paper's largest model is ~50× smaller,
  no Indic/Odia language is tested, the number is a loss-optimum (not a
  fixed-share ceiling), and the paper explicitly shows the optimum
  *decreases* with model size.

## Key Findings
- 15–20× is an **optimum** (the loss-minimizing r), not a "safe ceiling"; the
  U-shaped overfitting frontier that ends the useful range moves *earlier*
  for larger models.
- "Mixture training" = each mini-batch samples from the target set with
  probability h and from the generic set with probability 1−h; generic data
  is assumed unlimited and never repeats. At the optimum the scarce lane is a
  small share (single-digit percent h for larger models).
- Scale grid: **101M, 143M, 192M, 340M, 539M, 805M non-embedding params**;
  target pools 10M–2.5B tokens; budgets ≈100×N tokens (bilingual) / 300×N
  (three-domain); >2,000 runs.
- Degradation is measured on **target-domain validation/test cross-entropy
  loss**; §21 adds English+German downstream benchmarks that "confirm the
  perplexity gains translate to downstream improvements."
- The paper cites Muennighoff et al. 2023 and explains the difference
  mechanistically: the never-saturating fresh generic stream acts as a
  regularizer.

## Q1. Verbatim statement of the 15–20× reuse tolerance, with section number

**Abstract (v1 and v2), verbatim:**
> "Across all settings, we find that repetition is a central driver of
> target-domain performance, and that mixture training tolerates much higher
> repetition than single-source training: scarce target corpora can be reused
> 15–20 times, with the optimal number of repetitions depending on the target
> data size, compute budget, and model scale."

**§1 Introduction, contributions list, verbatim:**
> "Crucially, abundant generic data sustains learning and unlocks far higher
> repetition than reported for single-source training without performance
> degradation, with optimal for target task performance repetitions reaching
> 15–20 times (Figure 2)."

**§4 Empirical Findings, subsection "Mixture Training Unlocks High
Repetition Tolerance," verbatim:**
> "Across all settings, optimal r increases steadily with the training
> budget, reaching up to 15–20 depending on model size and dataset size,
> substantially exceeding the widely used rule-of-thumb of <4 epochs for
> single-source data-constrained training (muennighoff2023scaling)."

The "15–20" is explicitly the *optimal* r (the value that minimizes target
loss), not a maximum-safe ceiling. Note §7 reports higher values for smaller
multi-domain pools (r≈30 for the "5×less" variant; law-predicted r_wiki=35,
r_peS2o=17), so 15–20 is a representative central figure for the
bilingual/main setups, not a hard universal bound.

## Q2. What is "mixture training"; batch fraction; is 15–20× a small lane inside a large mixture?

**§3 Methodology, verbatim (two-source mixture definition):**
> "We consider a mixture pretraining setup with two data sources, where one
> target source has limited size and a generic source provides effectively
> unlimited data."

with h defined verbatim as:
> "h∈[0,1] the fraction of D_total devoted to the target domain."

and the repetition factor (Eq. 3.1), verbatim:
> "r = h · D_total / D_target."

**§3, sample-level mixing, verbatim:**
> "Data sources are mixed at the sample level: each mini-batch contains
> examples sampled independently from the target set with probability h and
> from the generic set with probability 1−h."

**§3, generic domain, verbatim:**
> "The generic domain is assumed abundant enough to never repeat."

**Answer to "small lane inside a large diverse mixture?":** Yes — a
**two-source** mixture (one scarce target lane + one unlimited generic lane),
and at the optimum the target lane is a *small* fraction of the batch for
larger models. §4, verbatim:
> "the target weight needed to reach optimal r varies widely, e.g., from
> 9.5% (101M) to 1.9% (539M) for the 50M dataset."

So the 15–20× reuse is achieved with the scarce corpus at roughly **2–10% of
the batch** (single-digit percent for the larger models), the remainder being
fresh generic English web text. It is *not* the reuse of a whole diverse
corpus, and *not* a many-lane mixture in the bilingual experiments (§7
separately extends to two constrained target lanes plus one generic lane).
§5 (Effective data) makes explicit that the never-saturating generic term is
what unlocks the high r; the scarce lane's contribution saturates.

## Q3. Model scales, token budgets, scarce-corpus size, and the ">2,000 runs" claim

**§1 contributions, verbatim:**
> "A systematic empirical study of over 2000 training runs spanning model
> sizes from 101M to 805M parameters, different target data sizes, and
> diverse data types: multilingual (German, French, Swahili), multi-domain
> (mathematics, scientific papers, Wikipedia), and quality-filtered subsets."

**§3, model family & budget, verbatim:**
> "Experiments use GPT-2-style autoregressive decoder-only Transformer
> language models spanning sizes from 101M to 805M non-embedding
> parameters... Models are trained for approximately 100×N tokens, where N is
> the non-embedding parameter count, a sufficient horizon to observe both the
> benefits and eventual degradation from data repetition."

**§10 Training Details (Appendix), discrete model sizes, verbatim
(GPU-hours line):**
> "A single training run requires approximately 40 GPU-hours for the 101M
> model, 64 for 143M, 100 for 192M, 264 for 340M, 600 for 539M, and 1200
> GPU-hours for 805M."

(So the discrete non-embedding sizes are 101M, 143M, 192M, 340M, 539M, 805M.
§10 also states context length 1,024 and, for the main setups, batch size
256 sequences.)

**Target-corpus sizes (multilingual), §3, verbatim:**
> "The target domain is German text from FineWeb2 (penedo2025fineweb2),
> artificially constrained to 50M, 100M, 500M, or 1B tokens... and an
> unlimited (no constraint) setting. The generic domain is English web text
> from FineWeb (penedo2024fineweb), treated as effectively unlimited."

**Multi-domain sizes, §3, verbatim:**
> "The target domain is OpenWebMath (paster2023openwebmath), a collection of
> mathematical web pages, constrained to 10M, 100M, or 1B tokens."
> "We additionally run three-domain experiments using Wikipedia and peS2o...
> with dataset sizes ranging from 10M–500M and 50M–2.5B, respectively."

**Three-domain budget, §9, verbatim:**
> "we train 101M models with a total training budget of 30B tokens
> (approximately 300×N)."

**Math setup horizon/tokenizer, §9, verbatim:**
> "The 101M–539M models are trained for 200K steps (13.1B tokens) and the
> 805M model for 1M steps (65.5B tokens), with a reduced batch size of 32
> sequences... These experiments use a SentencePiece tokenizer
> (kudo2018sentencepiece) trained on C4 (raffel2020exploring) with a
> vocabulary of 32,000 tokens, rather than the GPT-2 BPE tokenizer used in
> other setups."

**Scarce-corpus size relative to total:** governed by r = h·D_total/D_target
(Eq. 3.1). Worked example from the paper's own numbers: a 143M model trained
at ≈100×N (~14.3B total tokens) on a 50M-token German pool, at the reported
optimal target weight, yields r on the order of 15–20 — i.e., the unique
target corpus is well under 1% of the unique tokens seen, repeated ~15–20
times, while the fresh generic lane dominates the token budget.

**Verification of ">2,000 runs including multilingual mixtures":** Confirmed
in the primary source — abstract says "more than 2,000 language-model
training runs"; §1 says "over 2000 training runs"; the multilingual mixtures
(German + French + Swahili targets against English generic) are explicitly
part of the grid. **Discrepancy flagged:** the concurrent paper "Mix, Don't
Tune" (arXiv:2605.13225) describes this work as spanning "101M–936M
parameters," but the primary source itself consistently states **101M–805M**
in its abstract, contributions, §3, and §10. The paper's own text (805M)
governs; the 936M figure is a secondary-source mischaracterization.

## Q4. Multilingual runs — a scarce non-English lane inside a majority-English mixture?

Yes. The primary multilingual setup is exactly a scarce non-English target
lane inside an unlimited-English generic mixture.

**§3, verbatim:**
> "The target domain is German text from FineWeb2..., artificially
> constrained to 50M, 100M, 500M, or 1B tokens... The generic domain is
> English web text from FineWeb..., treated as effectively unlimited. To
> verify that findings are not language-specific, we run 50M, 100M, and 500M
> data size experiments with French and Swahili as target languages, also
> derived from FineWeb2. Evaluation is done on a held-out set of FineWeb2
> for the corresponding language."

**§4, verbatim (which setup the headline results use):**
> "We present results primarily through the German–English bilingual setup
> due to space constraints, simulating the low-resource scenario with
> German."

**§11 (Appendix, "Consistency of the Findings Across Languages and
Domains"), verbatim:**
> "We replicate the experimental grid for French and Swahili – languages that
> differ substantially from German in morphology, script frequency, and
> available web data – and observe qualitatively identical behavior in all
> cases... We further verify these patterns on non-language domain splits
> (Wikipedia, peS2o, OpenWebMath mixed with generic English data), confirming
> that the repetition dynamics are a general property of mixture training
> under data constraints rather than an artifact of any particular language
> pair."

**Languages / shares / corpora:** German (primary), French, Swahili
(verification, 50M/100M/500M pools only); target corpora from FineWeb2,
generic English from FineWeb. Optimal shares single-digit percent for larger
models (§4: "9.5% (101M) to 1.9% (539M) for the 50M dataset"). **No Indic
language, and specifically no Odia, is tested — NOT PRESENT.** The "not
language-specific" claim rests on German/French/Swahili only, all
non-Brahmic-script.

## Q5. What degrades at the reuse ceiling and how it is measured

**Primary metric = target-domain validation/test loss (cross-entropy).**
§3, verbatim:
> "Evaluation is done on a held-out set of FineWeb2 for the corresponding
> language."

**§9 (multilingual setup), verbatim:**
> "Evaluation is performed on 10,000 samples from held-out test sets of both
> FineWeb2 (target language) and FineWeb (English), allowing us to measure
> both target-domain and generic-domain loss at each checkpoint."

**Degradation description, §4 "Data Repetition Leads to Predictable
Overfitting," verbatim:**
> "When h forces high repetition, loss first improves then rises sharply,
> reflecting overfitting. Target datasets of larger size delay this
> degradation because the same h produces less repetition (Eq. 3.1).
> Crucially, across all settings, overfitting onset is governed by the
> repetition factor r alone... but the same r consistently triggers
> degradation regardless of how it is reached."

**Figure 1 caption, verbatim:**
> "(a) Repetition factor r grows with training tokens; beyond the repetition
> frontier, loss begins to increase. (b) German validation loss vs. training
> tokens. Stars indicate overfitting onset."

**Larger models overfit earlier, §4, verbatim:**
> "At h=20%, the larger models eventually overfit (increasing target loss),
> while the smallest models still improve. This happens because larger
> models memorize the data more easily. Yet in every case, larger models
> reach lower minima before degradation sets in."

**Downstream evals (both loss AND benchmarks): §21 (Appendix, "Downstream
Benchmark Evaluation"), verbatim:**
> "We evaluate downstream task performance for the best-loss configurations
> from Figure 6 (one checkpoint per model size and data pool combination,
> selected at the training step that minimizes German test loss). We use
> seven benchmarks covering reasoning, commonsense, and language
> understanding: ARC-Challenge and ARC-Easy (Clark et al., 2018) (science
> question answering), HellaSwag (Zellers et al., 2019) (commonsense
> sentence completion), LAMBADA (Paperno et al., 2016) (long-range word
> prediction), PIQA (Bisk et al., 2020) (physical intuition reasoning), SciQ
> (Welbl et al., 2017) (science multiple-choice), and WinoGrande (Sakaguchi
> et al., 2020) (coreference resolution). Each benchmark is evaluated in
> both English (original) and German (translated), allowing us to assess
> both target-domain and non-target-domain capabilities from the same
> checkpoint."

**§21 findings, verbatim:**
> "German benchmark performance improves consistently with both model size
> and target data pool size, confirming that the perplexity gains translate
> to downstream improvements. English performance decreases as more training
> budget is allocated to German (higher h), reflecting the expected
> trade-off between target and non-target domains. Larger models partially
> mitigate this cost: the 539M model retains 48.6% English average even at
> the highest German allocation, compared to 39.7% for 101M."

**Answer:** The reuse ceiling is defined and measured on **target-domain
validation/test cross-entropy loss** — the "repetition frontier" beyond
which target loss rises, with onset governed by r alone. Downstream
benchmarks (§21) are secondary confirmation, computed only on best-loss
checkpoints and only for German. The 15–20× is fundamentally a **loss-based
optimum**, with downstream evidence as corroboration rather than definition.

## Q6. Reconciliation with Muennighoff et al. 2023 (~4-epoch result)

The paper cites Muennighoff et al. 2023 (arXiv:2305.16264) repeatedly and
explains the difference explicitly.

**§1, verbatim:**
> "Prior work has studied these two dimensions separately.
> muennighoff2023scaling derive scaling laws for data-constrained training,
> showing that up to 4 repetitions over a fixed monolithic dataset are
> nearly as valuable as unique data. However, this result, widely adopted as
> a practical ceiling for data repetition, applies to single-source training
> where all tokens are repeated. In mixture pretraining, only the
> constrained domain is repeated while the generic domain continues to
> supply fresh tokens, which is a structurally different regime."

**§2 Related Work, verbatim (cites the 16- and 40-epoch numbers):**
> "Relating to our work, muennighoff2023scaling generalize Chinchilla to a
> single data-constrained domain, finding that repeating data up to
> approximately four epochs causes negligible degradation, with meaningful
> gains extending to roughly 16 epochs and ending at 40. They propose
> scaling laws that model the diminishing value of repeated tokens."

**Mechanistic explanation, §4, verbatim:**
> "The difference stems from the generic domain, which provides a continuous
> supply of fresh tokens that effectively regularizes training and allows
> the model to absorb far more target-domain repetition before degradation
> sets in."

**Formal explanation, §5 (Effective data), verbatim:**
> "the unsaturated (1−h) D_total term formalises why mixture training
> tolerates far more repetition than single-source training (Figure 4):
> generic tokens never saturate, so they keep D_eff growing even when the
> target contribution has plateaued."

The paper builds directly on Muennighoff's functional form. §5, verbatim:
> "Following muennighoff2023scaling, we define the effective contribution of
> the target domain as D_T = D_target(1+ρ(r))..."

and uses Muennighoff's law as a baseline ("Domain-agnostic
(muennighoff2023scaling)") that "fails completely" in this mixture regime
(§6, Table 1: German weighted-R² of −40.7 for the domain-agnostic baseline
versus 0.95 for the paper's L_fix).

*Context from the Muennighoff primary source itself* (arXiv:2305.16264,
NeurIPS 2023 — cited to characterize the ~4-epoch claim, not as text of
2605.12715): abstract states "training with up to 4 epochs of repeated data
yields negligible changes to loss compared to having unique data"; an 8.7B
model trained four epochs "finishes training with only 0.5% higher
validation loss than the single-epoch model"; ~400 runs on C4 up to 900B
tokens / 9B params. Their ~16-epoch figure is the half-life of diminishing
returns and ~40 the point of near-zero marginal gain. 2605.12715's §2
summary faithfully reflects these.

## Q7. Stated limitations (scale, domain, share, tokenizer, language) and scale-extrapolation caveats

**Thinnest verbatim coverage — flagged, not reconstructed:**
- **§22 "Limitations" — full body text NOT RETRIEVED** (confirmed to exist
  in the ToC of both versions).
- **§19.5 size-extrapolation "Limitations" — NOT RETRIEVED.**
- **§19.6 "Size Extrapolation: French and Swahili" — NOT RETRIEVED.**

What the retrieved main body states that bears on extrapolation:

**Scale bounded at 805M; optimum shrinks with scale — §4, verbatim:**
> "At h=20%, the larger models eventually overfit (increasing target loss),
> while the smallest models still improve... larger models reach lower
> minima before degradation sets in, and the best-loss envelope consistently
> favors larger models at every training budget. Scaling up remains
> beneficial even under tight data constraints, but the optimal operating
> window narrows with model size. This is consistent with Figure 4, where
> the optimal repetition decreases with model size."

**Extrapolation validation ceiling — §6, verbatim:**
> "To test extrapolation for L_fix, we fit on the first 50% of training
> steps and test on second half. For L_size, we fit on all but the largest
> model scale, and test on the held-out largest model scale."

So the largest scale at which cross-scale extrapolation is *tested* is the
held-out **805M** model — ~50× smaller than a 40B target.

**Language caveat:** only German/French/Swahili (§3, §11); no Indic/Odia —
NOT PRESENT. **Tokenizer caveat:** GPT-2 BPE 50,257 for bilingual/quality
runs; 32K SentencePiece for math only (§9, §10); no Indic-script or
large-vocab tokenizer. **Mixture-share caveat:** optimal r is a joint
function of (N, D_total, D_target, h) (Abstract; Eq. 3.1); the paper
recommends solving for optimal h via the fitted law (§6, Eq. 6.1) and does
not study a fixed small share held independent of that optimization.

## Assessment (grounded strictly in the quoted material)

**Structure aligns:** the Odia plan is exactly the paper's regime — scarce
non-English lane at a small share inside an abundant mixture, only the
scarce lane repeating; 653M sits inside the tested pool range; single-digit
shares match the reported optima. The paper supports the *qualitative*
claim that such a lane can be reused well beyond 4 epochs.

**Four extrapolations block direct transfer of the number:**
1. **Scale (decisive):** 805M → 40B is ~50×, validated only to 805M, and the
   paper's own trend says optimal r FALLS with scale.
2. **Language/script:** German/French/Swahili only; no Brahmic script.
3. **Share/budget:** 15–20 is an optimum to be *recomputed* from the law for
   the actual (N, D_total, D_target, h), not a transferable constant; a
   fixed floor ≠ the loss-optimal share.
4. **Measurement:** loss-optimum, not a downstream guarantee at scale.

**Bottom line:** cite it to kill the hard ~4 ceiling for mixture lanes;
derive the actual Odia operating point with the paper's own method (proxy
ladder + Eq. 6.1); treat 15–20 as a loose upper anchor to validate, not a
setting to adopt.

## Recommendations (carried into M2/S5)
- Do not hard-code 15–20 Odia epochs from this paper.
- Fit the repetition-aware law on our own proxy ladder (real Odia corpus,
  real generic mixture, production tokenizer); sweep the share; solve for
  optimal r; extrapolate — replicating §6.
- Gating signal: if the proxy ladder reproduces "optimal r decreases with
  scale," expect the 40B-optimal Odia r BELOW 15–20 and plan the floor to
  keep r at or under the top-of-ladder optimum.
- Measure loss AND downstream Odia benchmarks across the full repetition
  range, not just best-loss checkpoints.
- Evidence that would move the answer: proxy fits showing optimal r rising/
  flat with scale (supports higher r); Odia downstream improving to r≈15–20
  at the largest proxy (supports the upper end); a generic lane that is not
  effectively unlimited relative to Odia exposure (weakens the
  regularization premise; safe r drops).

## Caveats
- §22, §19.5, §19.6 NOT RETRIEVED — read directly before final citation.
- v1 vs v2 substantively identical; metadata/citation-format differences
  only; abstract dates 12 vs 15 May 2026.
- Secondary-source discrepancy: "Mix, Don't Tune" (arXiv:2605.13225) states
  "101M–936M params"; the primary source says 101M–805M throughout. Primary
  governs.
- Nothing above is stated as verbatim unless actually recovered; unverified
  items are labeled NOT RETRIEVED / NOT PRESENT.

---
## Dated notes (append below; never edit above)
- 2026-08-07: promoted to Tier 1 on receipt of the per-question verbatim
  dossier. Open action: §22 / §19.5 / §19.6 direct read.
- 2026-08-08: **Direct fetch of v2 HTML. Main body now verified verbatim** —
  every quote in the dossier checks out (§3 methodology, Eq 3.1, §4 findings
  incl. "the optimal repetition decreases with model size", §5 D_eff
  formulas, §6 Eq 6.1). Authors confirmed: Sedova, Seto, Schluter, Ablin
  (Apple/ITU), v1 12 May / v2 15 May 2026.
  **§22 / §19.5 / §19.6 STILL NOT RETRIEVED** — the HTML render truncates
  before the appendices on both attempts. Open action stands; try the PDF.

  THREE NEW FINDINGS not in the dossier:
  1. Table 1 (test wR²): L_fix scores 0.95 German / 0.88 Maths / 0.71
     Quality / 0.80 Wiki-peS2o. But **L_size — the CROSS-SCALE
     extrapolation formula — scores only 0.65 German / 0.73 Maths**, fitted
     on smaller models and tested on the held-out largest. Their own
     size-extrapolation quality is mediocre; another reason the 15-20
     figure does not transfer upward.
  2. Table 2 (tokens wasted vs oracle by following each law's predicted
     optimum): **L_fix median 26%, mean 34%, p90 76%.** Even the best law
     wastes a quarter of tokens at the median. Budget accordingly if we run
     the Eq 6.1 procedure.
  3. §4 "Broad Target Data Filters Can Beat More Repetitions" —
     **relaxing a quality threshold to get more data beats repeating a
     narrow high-quality slice.** At 30B tokens, Q90-99 reaches loss 2.33
     vs 2.80 for Q99-100. Q99-100 tolerates only h<=0.1 without
     overfitting; Q90-99 supports h up to 0.4.
     DIRECT INDIC CONSEQUENCE (own analysis): this argues for admitting
     Sangraha's PDF bucket (lower confidence, ~13.9B more tokens) rather
     than repeating web-only 3-4x — the opposite of our current draft. Not
     a settled call: their quality axis is a classifier threshold, ours is
     a PROVENANCE question (translated vs native), which is a different
     kind of degradation. Flag as an open trade in the report, do not
     silently flip the plan.
