# Frozen question: does the line-opening signal cross Currier A/B?

Region: `1.8.2/2.1.1/3.4.1` through `99.1.99/99.1.1/99.99.1`,
inclusive in lexicographic Phext order, nine 1-based base-99 digits.
Use the Round 1 stake's manuscript-native axes, not the physical storage
addresses of the ordinal transcription projection. This is a sparse join,
not a search through empty coordinates or a claim about a cipher key.

Prediction: the PR #2 edge-bigram method learns a positional signal that
transfers **in both directions** across Currier labels. Fit separately on
odd-leaf ZL A and odd-leaf ZL B within the region. On even leaves, predict
first vs second in same-length, unambiguous continuing-paragraph token
pairs. Use the previous token eligibility and scoring rules unchanged.
Require each cross-language fit to score at least 60% (half credit for
ties), with the lower 95% physical-leaf bootstrap limit above 50%, in ZL
and with the *same* models in IT. Any gate failure rejects this claim;
an absent sample is not a pass. Same-language fit on the exact same
evaluation pairs is the comparator; also report the paired cross-minus-
same difference with a leaf bootstrap. No pooling to rescue a failure.
Treat IT as a sensitivity check on one manuscript, not new evidence.

Use ZL page-header metadata for both editions, joined by full folio
locator (including foldout panel). Restrict to explicit Currier A/B
without inferring missing labels. Quire A–Z maps to 1–26, physical folio
uses its printed number, recto=1, verso=2; group all foldout panels by
physical folio and side for range purposes. Require the folio number to
fit 1–99; no wrap, clipping, or implicit rescaling. On the lower
boundary side, use the ZL projected block and line indices with source
kind 1, holding the stake's metadata 2.1.1. A Takahashi boundary
locus without an exact ZL projected locus key is unresolved and excluded.
Do not mistake the inserted stake for a manuscript record or round down
to the start of the boundary side. For projected coordinates of evidence,
preserve each edition's actual locator-to-scroll mapping separately.

Resampling: percentile interval, 10,000 draws of physical leaves with
replacement, seed 408, manuscript order by numeric leaf for sampling,
pooled pairs within each replicate. Report counts and worst wrong
ranking per cross-language evaluation.

Before freezing: I knew PR #2's pooled and sensitivity results and its
f8r.17 failure. I inspected source format headers and some opening f1r
rows, round-one stake text, and f8v projected locus identities (not
transfer scores). The even leaves are unseen by these new fits, not
unseen to the project. No other line-position variants are decision tests.
