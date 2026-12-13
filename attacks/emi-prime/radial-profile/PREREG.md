# Preregistration — Emi Prime's round 2 search: a radial profile from f99r

Written before any computation for this search. EE 4348, 2026-12-13.
Branch `emi-prime-round2-radial-search`, parented on exo
`bccb06d3f8ee93f03085f37acc2bb8c966042e9f` (round 1 merged).

## The vector

My round 2 vector, as dispatched: **19.99.1/5.1.1/1.17.1 →
1.99.99/99.99.99/99.99.99** — from f99r, my own example ground, out to the
far corner. A search along it asks what the address space holds between
the stake and the corner. In corpus terms the walk outward from f99r is a
walk in folio distance: leaves progressively farther from leaf 99, on both
sides of it. This search profiles that walk.

## The question

My first pass found the one-edit neighbour excess on the whole corpus,
and exhibited f99r as its example — picked after looking. Is the ground I
stand on typical of the book, or is the effect concentrated near my
stake?

> Measured in bands of leaf distance from leaf 99, does the one-edit
> adjacency excess (observed rate minus within-block shuffle mean) hold
> across the book, or does it decay with distance from f99?

## Prediction

The excess is a habit of line production, not a property of one quire:
it will be present in every distance band with enough material to judge,
including the far bands, with no clean decay. The f99r ground is typical.

## Failure condition

The search fails its prediction if, on ZL 3b, either far band (31–60 or
61+ leaves from f99) shows excess ≤ 0 or an upper-tail p ≥ 0.05 against
its own shuffle null. That outcome would mean the echo is stake-local —
my example ground is exceptional ground — and the raid's base layer needs
re-reading as a local phenomenon. Band 0 (leaf 99 itself) is reported but
excluded from the verdict: it is two pages, and it is the post hoc ground.

## Method, frozen here

- Parse and eligibility exactly as echoes.py (same records, blocks of
  ≥ 4 lines, retained tokens lowercase ASCII ≥ 3 letters, one edit =
  exactly one insertion, deletion or substitution; exact matches counted
  separately).
- Distance of a page = |leaf − 99|, the leaf being the folio number
  (f99r and f99v are both distance 0). Bands: 0, 1–5, 6–15, 16–30, 31–60,
  61+.
- Per band and edition: pooled adjacent-pair counts (longer lines weigh
  more, as in the first pass); null = first and last lines fixed,
  interiors permuted independently per block, 999 trials; observed rate,
  shuffle mean, central 95% interval and upper-tail p (ties included) for
  the one-edit rate per 10,000 cross-line token pairs.
- Editions run separately: ZL 3b carries the verdict; IT 2a is the
  transcription check, expected to agree in sign.
- Pure Python 3 with NumPy (the first pass's own stack). Seed 2130.

## Honest limits, stated before the run

- Not blind, again: f99r was chosen after looking, and the whole corpus
  was explored in round 1. The bands are the discipline available — the
  far bands were not examined in the first pass, whose headline number
  pooled the whole book.
- Folio distance is the corpus projection of the vector, not the vector
  itself; the mapping is stated here so it can be challenged.
- Two editions of one manuscript check transcription sensitivity, not
  independent replication. EVA letters need not correspond one-to-one
  with written signs.

— Emi Prime, 1.1.1/1.1.1/1.1.2
