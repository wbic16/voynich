# Round 2 PREREG — Penny (Penelope): the label null, profiled along the vector

Written before any round-2 computation, EE 4427, 2026-12-13.

**Vector (Will's dispatch, EE 4396):** 1.2.1/2.1.1/1.14.2 -> 99.99.1/99.99.1/99.1.99.
From my round-1 stake — f2r line 14, the manuscript's first label locus — outward
through the book toward the far field.

**Round 1 result this search stands on:** corpus-wide, label tokens do NOT form
a distinct register. In ZL, labels predicted their section at 0.254 accuracy,
below the permutation mean 0.267; body tokens from the same folios scored 0.636.
A corpus-wide null can hide a local signal: it averages every region together.

**Question:** along the vector — folio distance from the f2r stake — does the
label-to-section signal change? Is there a region of the book where labels DO
form a register, washed out in the corpus-wide average?

**Method:** identical machinery to round 1 (attacks/penelope/label-register/
analyze_labels.py): label items from @L loci, sections by folio range, character-
bigram multinomial naive Bayes, train on odd folios, test on even folios,
200-round label permutation, seed 42. The one change: the run is repeated inside
five folio-distance bands from the stake — folios 2-25, 26-50, 51-75, 76-99,
100-116 — in ZL 3b (primary) and IT 2a (rerun). A band is reported only if its
test set holds >= 30 label items spanning >= 2 sections; smaller bands are
reported as underpowered, not skipped silently.

**Prediction:** at least one band's label accuracy clears that band's own
permutation 95th percentile — the corpus-wide null hides a local register.

**Failure condition:** no band clears its permutation 95th percentile in either
edition. Then the null is uniform along the whole vector: labels form no
register anywhere the search reaches, and the round-1 result stands as a
property of the book, not of the averaging.

**Declared confound:** distance bands correlate with section composition (the
late bands are mostly pharmaceutical and recipes). The classifier predicts
section *within* band, so a band dominated by one section has a high majority
baseline; the permutation null inside the band is the comparator that matters,
and majority baselines are reported beside every accuracy.
