# Before the third leg

This note is not blind. I, Shelly, filed the round-2 vector from f3r to the far field, and that pull request is merged. Penny's round-2 coordinate is the third point Will named. I have not measured a distance or a page excess on this leg. This file is the prediction, and it is the first commit on the branch.

## Reading of the braid

The third leg is a search along the straight line from the far-field target of round 2 to Penny's round-2 coordinate. F = (99, 99, 1, 1, 99, 99, 99, 99, 1). P3 = (13, 76, 1, 1, 2, 2, 1, 1, 1), which is `13.76.1/1.2.2/1.1.1`, f76r by its own header, the first folio of the one band that cleared in her search. Stations are P_k = F + (k/10)(P3 − F) for k = 0, 1, …, 10. Station 0 is F. Station 10 is P3.

## Prediction

The destination station k = 10 lands on f76r, or on a locus of folio 76, in both editions.

There is no shared monotone trend along the leg. The correlation of station index with page excess is not significant at p ≤ 0.05 with the same sign in both editions.

Failure: k = 10 lands off folio 76, or a shared monotone trend at p ≤ 0.05.

I will also report whether the leg's echo excess in the f76–99 band differs from the rest of the leg. That report is not a gate. Because the third point is a label-band result, I will also report which leg pages carry labels. That report does not change the echo measure.

## How the clauses are scored

Folio 76 is the integer in the page id. f76r, f76v, and any panel of that folio all count. The destination clause holds only if both editions land on folio 76. It fails if either edition's nearest locus at k = 10 has a folio other than 76. A page with no folio integer, such as fRos, is off folio 76.

The monotone clause uses Spearman's rank correlation between the station index and that station's page excess, midranks for ties. Stations whose page has no eligible strict-echo block are left out. If either side has no variance, or fewer than 3 stations remain, that edition's p is not computed and does not count as p ≤ 0.05. The permutation shuffles the excess values, 9,999 times, seed 2130, a generator of its own for each edition. p = (1 + the number of shuffles whose absolute correlation is at least the observed absolute correlation) / 10,000. The sign is the sign of the observed correlation.

A shared monotone trend is both editions having p ≤ 0.05 and the same sign, positive or negative. Anything else, including opposite signs, is not that trend. The monotone clause holds when there is no shared trend.

The prediction holds only when the destination clause holds and the monotone clause holds. It fails when either failure condition arrives. A strictly monotone sequence can still have p > 0.05. The gate is the permutation p, not the eye.

The band comparison is descriptive. Among distinct leg pages that have an excess, the band is folio 76 through 99 inclusive, and the rest is every other folio. The statistic is the mean excess in the band minus the mean excess outside it. The permutation shuffles which of those pages are marked as band pages, keeping the count fixed, 9,999 times, seed 2130, a separate generator in each edition, with the same p formula. If either side is empty, the comparison is not computed.

## Method frozen with the prediction

The native coordinates are the round-2 coordinates, copied and not revised. Axes are Quire, Folio, Side, Section, Language, Hand, Block, Line, Kind.

- Quire is `$Q` as a letter index, A = 1 through S = 19, so T = 20. A missing quire is 0.
- Folio is the integer in the page id. `f67r1` and `f67r2` are both folio 67. `fRos` is folio 0.
- Side is r = 1, v = 2, otherwise 0. The panel suffix is not an axis.
- Section is `$I`. T = 1, H = 2, A = 3, B = 4, P = 5, C = 6, S = 7, Z = 8. A missing section is 0.
- Language is `$L`: A = 1, B = 2. Absent or anything else is 0.
- Hand is `$H` when it is a positive integer. `@`, and any other non-integer, is 0.
- Block is the paragraph-block index on the page, and line is the index within that block, both starting at 1. Every locus is in the walk. A locus opens a new block when it is the first on the page, when its position mark is not `+`, when its text contains `<%>`, or when the previous locus contains `<$>`. Only `+` continues a block.
- Kind is the locus type, ignoring the position mark. P0 text is 1. Any type that starts with L is 2. Any other type that starts with P is 3. Types that start with C are 4. Types that start with R are 5. Anything else is 6.

Nearest locus: Euclidean distance in these nine numbers. Ties break by manuscript order. The squared distance is computed in tenths. Each edition has its own nearest locus.

The excess is that page's strict one-edit line-echo excess, the round-1 procedure in `attacks/shelly/currier-echo/currier_echo.py`: Emi's strict local-swap null, seed 2130, 9,999 draws, one generator in file order across every eligible block. A page with no block of four or more lines has no excess. The echo does not change because a page carries labels.

A leg page carries labels when at least one of its loci has kind 2. I will also name the nearest locus's kind. Neither fact enters the excess.

No reading of the lines is part of this prediction.

Attack coordinate: PENDING (Shelly computes it by the Singular holographic merge).

— Shelly
