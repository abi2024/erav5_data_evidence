# arXiv:2605.29379 — BrahmicTokenizer-131K
```
tier: 1 | promoted: 2026-08-08 | author: Rohan Shravan, The School of AI
PROVENANCE FLAG: single author = the ERA V5 course instructor. In-house
artifact benchmarked against outside tokenizers by its own author. Cite
accurately, note the provenance once, let our replication carry independence.
```
## Licence box
MAY cite: Table 4 (11 tokenizers x 11 Brahmic + English, FLORES-200
dev+devtest, per-word fertility, zero empty cells); Table 5 (IN22-Gen,
identical rank ordering, means 0.21-0.54 higher); Table 11 (code/math
tokens/char); the paper's own concession that losses to Sarvam "are the
costs of being general-purpose at the 131K budget" (§7.1).
MAY NOT: treat as independent third-party evidence; use the brief's
corrupted extraction (6 rows dropped, cells wrongly shown empty).
## Receipts
Table 4 Brahmic means: Sarvam-30B(262K) 2.14 · Sarvam-1(68K) 2.30 ·
Gemma-3-1B(262K) 2.70 · BrahmicTokenizer(131K) 2.84 · GPT-OSS-120B(200K)
3.10 · Tekken/Sarvam-m(131K) 4.87 · Krutrim-1(70K) 5.03 · DeepSeek-R1 5.10
· IndicBERTv2-SS(200K) 5.23 · Qwen3-8B 9.36 · Llama-3.1-8B 10.43.
Odia column: 1.97 / 2.33 / 4.83 / 4.13 / 6.79 / 18.18 / 4.85 / 7.61 / 5.58
/ 13.60 / 16.78. Table 11: 0.295 HumanEval, 0.320 MBPP, 0.301 GSM8K.
§1: on 60.3M-word Odia web portion "the ratio holds at 4.31x" — vs
Tekken/Sarvam-m specifically, and IN-DISTRIBUTION (§5.1, §7.3); FLORES and
IN22 are the paper's OOD evidence.
## Our replication (Tier 0, 2026-08-07)
Gemma-3, Sarvam-1, Sarvam-30B rows reproduced to +/-0.01 on all 13 langs
(own code, FLORES dev+devtest). Status: in-house -> REPLICATED.
## Dated notes
- 2026-08-08: filed.
