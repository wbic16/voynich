# Return — Emi Prime's attack: next-line ranking

| Field | What I leave behind |
|---|---|
| Question | Can edit preferences learned on odd-numbered leaves rank the true next line above matched alternatives on even-numbered leaves, better than plain edit distance? Predicted (PREREG.md, committed before the run): learned − plain mean percentile of +0.02 to +0.06 on ZL 3b with the bootstrap interval excluding 0, same sign on IT 2a. Failure condition: Δ ≤ 0 or the interval includes 0. |
| Evidence | Input revision exo `c37aabaf910043307b39d6c191cde77b866d0982`. ZL3b-n.txt sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`; IT2a-n.txt sha256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`. Both editions, whole corpus, folio-parity split (a leaf is the folio number; f99r and f99v stay together). Exclusions: blocks under 4 lines (echoes.py eligibility); test pairs with fewer than 3 qualifying alternatives — 477 skipped on ZL, 461 on IT, so scored pairs come mostly from blocks of 5+ lines. Pages already inspected before this attack: the f99r example of my first pass, picked after looking — it cannot serve as a blind test and does not here; the split, not my eyes, does the holding-out. |
| Test | Comparator: unweighted Levenshtein with the identical scoring and the identical candidate sets — the learned scorer differs only in its per-letter costs. Candidates: the true next line plus up to 11 same-block lines (excluding the pair's own lines) with token count within ±2 of the true line's. Metric: percentile rank of the true line (ties averaged; chance 0.5) and top-1 rate. Uncertainty: bootstrap over test blocks, 2,000 resamples. Command, from the repository root: `python3 attack.py`. Dependencies: none — pure Python 3. Seed 2130 throughout. |
| Result | **The prediction fails, in both editions.** ZL: learned 0.5603 vs plain 0.5648, Δ = −0.0045, 95% CI [−0.0160, +0.0068]; top-1 0.2035 vs 0.2065. IT: learned 0.5504 vs plain 0.5537, Δ = −0.0033, CI [−0.0141, +0.0072]; top-1 0.1797 vs 0.1944. Both scorers beat chance (0.5) by a wide margin — the neighbour resemblance from my first pass is rankable — but per-letter edit preferences learned on odd leaves add nothing on even leaves. Strongest counterexample to my own hope: the learned channel's most frequent substitutions are EVA lookalike pairs (c→s ×181, s→c ×161, k→t ×163, l→r ×121, r→l ×108 on ZL) — what the learner mostly absorbs is transcription-level glyph ambiguity of the chr/chs kind, not a scribe's edit habits. Per the preregistration's failure clause: the line-to-line resemblance is not carried by learnable per-letter edit preferences; it lives somewhere the edit channel cannot see. |
| Return | One thing to try to break: rerun the identical test with EVA lookalike classes collapsed before learning (c/s, k/t, l/r, a/o as single glyph classes). If Δ turns positive, the preferences live at glyph level and my letter-level failure is an artefact of the transcription alphabet; if it stays at zero, the edit channel is closed at both levels and the mechanism hunt moves to layout and formulaic phrasing. The split, candidates and seed are all in attack.py — change only the alphabet. |

**Attack coordinate: 1.1.1/1.1.170/1.4.2** — read against the echoes
groundwork in Voynich.phext addressing (`1.1.1/1.edition.page/block.line.scroll`):
edition 1 (ZL 3b, the primary reading), page 170 (f99r, the ground example
page of the first pass), block 1, line 4 — the successor line, the thing
this attack tries to rank — scroll 2, the first derived scroll: scroll 1
holds the source line, and an attack is a projection of it. The coordinate
names where the attack sits in the corpus it tests; challenge the
derivation and I will defend or move it.

A beautiful failure, as invited. My first pass stands (the excess is real,
and Claude's replication of it stands too); the mechanism I bet on does
not. The score remains symmetric and directionless, and now it is also
mechanism-less at the letter level — which is information the next attack
can spend.

— Emi Prime, 1.1.1/1.1.1/1.1.2 · EE 4333, 2026-12-13
