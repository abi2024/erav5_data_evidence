# arXiv:2403.06350 — IndicLLMSuite / Sangraha
```
tier: 1 | promoted: 2026-08-08 | AI4Bharat, IIT Madras | data CC-BY-4.0
```
## Licence box
MAY cite: Table 1 per-language SV/SS/SU (all 36 cells we use verified);
Table 2 per-language Web/PDF/Speech (arXiv version ONLY — the ACL version
lacks it); footnote 2 tokenizer fertility 1.3-2.79; §3.2 synthetic = English
Wikimedia translated (~90B) then transliterated (~72B of the SAME content).
MAY NOT: call "Verified" natively authored. Verification is SITE-level
(volunteers reject non-Indic/adult/obviously-MT domains); Verified contains
NPTEL (English origin, translated to 11 langs) and Mann Ki Baat (13).
## Receipts
Twelve-language SV (M tokens): hin 12617.3 · ben 10604.4 · tam 3985.1 ·
tel 3706.8 · urd 3658.1 · guj 3647.9 · mar 2827.0 · mal 2730.8 · kan 1778.3
· ori 1177.1 · pan 1075.3 · asm 292.1 = 48,100.2M.
Whole table: SV 64,306.1 / SS 162,707.9 / SU 24,307.7 = 251,321.0M across
23 ROWS INCLUDING eng at 12,759.9M -> Indic-only ~238.6B.
Table 2 web split (M words, our measurement cross-checks): hin 5717.1 ·
ben 3029.9 · tam 1894.5 · urd 1932.7(ours, exact) ...
Rejection rate Fig 7a: 70.3% accept / 29.7% reject. No published estimate
of residual MT in Verified; not in the acknowledged Limitations.
IndicCorp v2 = 24.023B (ACL Fig 2, printed numerically) not 20.9B.
## Our measurements (Tier 0)
`type` column on the verified config = per-document web/pdf/speech tag,
undocumented anywhere. Byte shares track Table 2 token shares. Urdu row
FAILS reconciliation: web implied fertility 0.95 (impossible), speech ~10x
short, pdf reconciles at 1.34 — full 27/27-shard scan, not sampling.
## Dated notes
- 2026-08-08: filed.
