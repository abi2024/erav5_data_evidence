# Verified single facts (too small for their own files)
```
tier: 1 | promoted: 2026-08-08 | append-only
```
## Gemma 4 (web-verified 2026-08-07)
Released 2 Apr 2026, Apache 2.0 (first Gemma under a standard OSS licence).
Five sizes: E2B, E4B, 12B, 26B A4B (MoE 25.2B total/3.8B active), 31B dense
(30.7B params). Context 256K (128K on E2B/E4B). Vocab 262,144 BPE with byte
fallback, 140+ languages, built from Gemini 3 research, native function
calling + configurable thinking. Tokenizer NOT weight-compatible with
Gemma 3. OUR CONFIG PULL (Tier 0): hidden 5376, tie_word_embeddings=True,
embed+head 1.409B = 3.52% of a 40B model.
## Trillion-7B (arXiv:2504.15431)
§6.3 verbatim: "our optimal Korean vocabulary size is situated between 1500
and 5000 tokens"; "using a smaller vocabulary can actually be beneficial
for Koreans, contrary to the established knowledge". CRITICAL SCOPE: the
ablation varies the count of KOREAN tokens inside a fixed larger
multilingual vocab, not total vocab size. 1.8B model / ~100B tokens.
They SHIPPED 24,552 Korean tokens (~5-16x their own optimum) trading
fertility-optimality for inference speed and context reach. Scoped to
Hangul; no claim about other scripts.
## Magic Correlations (arXiv:2602.11217, GDM/Google Research/EPFL)
Thesis is knowledge transfer PT->SFT; the mixture-extrapolation material is
Appendix C.4 + one §5 paragraph. Verbatim: "MNLI shifts from r = 0.12
(240M) to r = -0.68 (1B)"; "conclusions about data mixture effects from
small-scale experiments may not extrapolate to larger models."
WEAK-DESIGN CAVEATS (cite with these): 2 scales only (240M, 1B); 9 mixtures
with only THREE distinct code proportions (25/35/45%), each aliased with a
different web source and curated share; text and Fig 15 caption disagree on
whether HellaSwag -0.94 is at 240M or 1B; no ARC-C figure given; all 20
benchmarks English.
## SWE-bench Verified retirement
OpenAI, Feb 2026, openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/
Verbatim: "at least 59.4% of the audited problems have flawed test cases
that reject functionally correct submissions." Primary source is OpenAI's
own post — NOT third-party as our first brief claimed.
## Nemotron counts (author-stated, HF cards)
Nemotron-CC-Math-v1 = 133B tokens (Math-4+ subset 52.32B).
Nemotron-CC-Code-v1 = 427.9B tokens.
