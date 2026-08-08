# arXiv:2512.18834 — Mix, MinHash, and Match
```
tier: 1 | promoted: 2026-08-08 | Sultan Alrashed, Francesco Orabona
verified: abstract + listing retrieved 2026-08-08 (paper confirmed real;
full Table 1/2 numbers NOT yet retrieved verbatim — see open action)
```
## Licence box
MAY cite (abstract, verbatim): "we found that over 40% of tokens across
major Arabic web corpora are duplicated between sources"; the method —
"cross-source agreement functions as a free, model-free quality filter:
content retained by multiple independent pipelines is more likely to
represent high-quality text"; applied to Arabic, Turkish AND Hindi,
"producing corpora that match or exceed the quality of the best
single-source baselines, while providing up to 4x more unique tokens."
MAY NOT (yet): attribute the 40%+ headline to Hindi — the abstract states
it for ARABIC. The Hindi-specific 41.5% (130.3B->76.2B) and the pairwise
overlap table (Sangraha-U<->CulturaX 81%, Sangraha-V <=11%) come from our
Tier-2 dossier and are NOT yet verified against the paper.
## Why it matters beyond the warning
This is not only "don't sum corpora" — it is a positive method: the
multi-source-agreement subset is a free quality filter. Directly applicable
to the Indic lane: union-dedup first, then use agreement degree as a
quality signal rather than discarding the redundancy.
## Open action
Retrieve Table 1/2 verbatim; confirm the Hindi pipeline arithmetic and the
Sangraha-Verified orthogonality claim before either enters the report.
