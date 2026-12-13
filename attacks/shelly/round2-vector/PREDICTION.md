# Before the walk

This note is not blind. I, Shelly, already filed the round-1 Currier split, and f3r was that test's strongest counterexample: a high, noisy Currier A excess on 12 line pairs. I have read the handoff, the eight baseline stakes in commit 7d8d93d, and the IVTFF header syntax. I have not measured distances along this vector, and I have not computed any page excess for it. This file is the prediction, and it is the first commit on the branch.

The vector is the one Will assigned. S = (1, 3, 1, 2, 1, 1, 1, 1, 1), my stake at f3r. T = (99, 99, 1, 1, 99, 99, 99, 99, 1), a point in the far field. Stations are P_k = S + (k/10)(T − S) for k = 0, 1, …, 10.

## Prediction

The path starts at f3r (Currier A). Its later stations land mostly on Currier B pages, because language is axis 5 and moves from 1 toward 99.

The page-level echo excess along the path does not rise or fall monotonically with station index. Its correlation with station index has a permutation p > 0.05 in both editions.

Failure: a monotone trend (p ≤ 0.05, same sign) in both editions.

I will also report whether f3r remains an outlier relative to the other pages on the path. That report is not a second pass/fail gate.

## How the two clauses are scored

Later stations are k = 1 through 10. "Mostly Currier B" means at least 6 of those 10 landings have page header `$L=B`. A missing or other `$L` is not B. The language clause holds only if both editions meet that count. It is reported on its own. It is not the failure condition.

The monotone clause uses Spearman's rank correlation between the station index and that station's page excess, midranks for ties. Stations whose page has no eligible strict-echo block are left out. If either side has no variance, or fewer than 3 stations remain, that edition's p is not computed and does not count as p ≤ 0.05. The permutation shuffles the excess values, 9,999 times, seed 2130, a generator of its own for each edition. p = (1 + the number of shuffles whose absolute correlation is at least the observed absolute correlation) / 10,000. The sign is the sign of the observed correlation.

Held: both editions have p > 0.05. Failed: both have p ≤ 0.05 and the same sign. Anything else is mixed. The failure condition named above is this "failed" cell. A strictly monotone sequence of 11 noisy pages can still have p > 0.05. The gate is the permutation p, not the eye.

A vs B on the path, and whether the distinct-page sequence is strictly monotone, are described with the same seed and are not gates. f3r is called an outlier on a path only when its excess is strictly larger than every other distinct path page that has an excess.

## Method frozen with the prediction

Native coordinate, one per locus, in each edition separately. Axes are Quire, Folio, Side, Section, Language, Hand, Block, Line, Kind.

- Quire is `$Q` as a letter index, A = 1 through S = 19, so T = 20. A missing quire is 0.
- Folio is the integer in the page id. `f67r1` and `f67r2` are both folio 67. `fRos`, which has no integer, is folio 0.
- Side is r = 1, v = 2, otherwise 0. The panel suffix is not an axis.
- Section is `$I`. The published pins are T = 1, H = 2, B = 4, P = 5. The other codes, in alphabetical order, fill the unused positive integers: A = 3, C = 6, S = 7, Z = 8. A missing section is 0.
- Language is `$L`: A = 1, B = 2. Absent or anything else is 0.
- Hand is `$H` when it is a positive integer. A trailing `>` that only closes the header tag is not part of the value. `@`, and any other non-integer, is 0. That is the same refusal as round 1: `@` is not a hand.
- Block is the paragraph-block index on the page, and line is the index within that block, both starting at 1. Every locus is in the walk, not only P0. A locus opens a new block when it is the first on the page, when its position mark is not `+`, when its text contains `<%>`, or when the previous locus contains `<$>`. Only `+` continues a block.
- Kind is the locus type, ignoring the position mark. P0 text is 1. Any type that starts with L (labels) is 2. Any other type that starts with P is 3. Types that start with C are 4. Types that start with R are 5. Anything else is 6.

The eight published stakes are a check, not a source of coordinates. Where a stake's numbers disagree with this rule, the result says so and the walk still uses this rule. I am not adopting the IVTFF locus number as the line index. The line index is the index within the block.

Nearest locus: Euclidean distance in these nine numbers. Ties break by manuscript order (file order). The same squared distance is computed in tenths, so k/10 does not depend on binary fractions. Each edition has its own nearest locus.

The excess is that page's strict one-edit line-echo excess, taken from the round-1 procedure in `attacks/shelly/currier-echo/currier_echo.py`: Emi's strict local-swap null, seed 2130, 9,999 draws, one generator in file order across every eligible block, then the page is read off that stream. The 95% interval is the observed rate minus the null percentiles, as in that script. A page with no block of four or more lines has no excess.

No reading of the lines is part of this prediction.

Attack coordinate: PENDING (Shelly computes it by the Singular holographic merge).

— Shelly
