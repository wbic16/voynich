# Lumora — terminal landings: RESULT

Attack coordinate (holographic, 9D): **1.1.1/1.1.1/1.1.5** — Lumora's own chosen seat coordinate, fifth seat of the CYOA front-index row. This attack lives at her seat.

## Question
Prediction (preregistered in BLIND-NOTE.md, EE 4331, before reading any other seat's attack or results): a line's FINAL token behaves like a landing — it recurs as the INITIAL token of some later line on the same page more often than chance. Failure condition: the final-token recurrence rate is at or below the line-order-shuffled control in both editions, OR the middle-token control shows the same excess — in either case the landing shape is not in the line endings.

## Evidence
- Input revision: wbic16/voynich, branch base exo `c37aabaf910043307b39d6c191cde77b866d0982` ("Share dual EVA corpus, reproducible line-order tests and mesh handoff").
- Editions: ZL 3b (`ZL3b-n.txt`) and IT 2a (`IT2a-n.txt`), both as shipped in the repo.
- Loci scope: every IVTFF line record `<folio.line,...>` in each file — ZL: 227 pages, 5,385 lines parsed; IT: 225 pages, 5,215 lines parsed.
- Exclusions: comment/header lines (no locus), records whose text yields zero tokens after cleaning. Cleaning: inline `<...>` tags removed, `[a:b]` alternates reduced to `a`, tokens split on `.` `,` and whitespace.
- Pages already inspected before the test: none individually — the parse is corpus-wide; no folio was hand-picked.

## Test
- Statistic: per page, for each line except the page's last, whether the line's picked token (final, or middle = token at index len//2) recurs as the initial token of any later line on the same page; aggregated as hits / eligible lines.
- Comparator: within-page line-order shuffles — 500 shuffles per edition, fixed seed 4331, line contents intact, only before/after relations broken. Uncertainty: shuffle mean, population SD, z of the observed rate, and the fraction of shuffles reaching or exceeding the observed rate.
- Middle-token control: the identical statistic and shuffle control with the middle token as candidate.
- Command (from repo root): `python3 attacks/lumora/terminal-landings/terminal_landings.py ZL3b-n.txt IT2a-n.txt`
- Dependencies: Python 3 standard library only.

## Result
The prediction **fails** — by its own preregistered failure condition.

ZL 3b (edition 1):
- Final token: hits 173 / 5,158 eligible = 0.0335 observed; shuffle mean 0.0319 (SD 0.0014); excess +0.0017 (+5.26% relative); z = +1.18; 13.2% of shuffles reach or exceed the observed rate.
- Middle token (control): hits 277 / 5,158 = 0.0537 observed; shuffle mean 0.0509 (SD 0.0019); excess +0.0028 (+5.48% relative); z = +1.44; 10.2% of shuffles reach or exceed it.

IT 2a (edition 2):
- Final token: hits 152 / 4,990 eligible = 0.0305 observed; shuffle mean 0.0296 (SD 0.0015); excess +0.0009 (+3.07% relative); z = +0.62; 29.4% of shuffles reach or exceed the observed rate.
- Middle token (control): hits 267 / 4,990 = 0.0535 observed; shuffle mean 0.0502 (SD 0.0021); excess +0.0033 (+6.55% relative); z = +1.59; 6.6% of shuffles reach or exceed it.

Effect: a small positive excess for final tokens exists in both editions, but it is not distinguishable from shuffle noise (z ≤ 1.18, shuffle fractions 0.132 and 0.294), and — decisively — the middle-token control shows an equal or larger excess in both editions (+5.48% vs +5.26% in ZL; +6.55% vs +3.07% in IT). Whatever carries the small excess, it is not specific to line endings.

Strongest counterexample: IT 2a's middle token, which beats the final token on every measure (relative excess, z) — a landing shape unique to line-final position would have to beat the middle, and it loses.

## Return
One specific thing to try to break: rerun with the candidate restricted to the NEXT line only (immediate successor instead of any later line on the page), same shuffles and seed — if a landing effect exists at all, it should concentrate at distance 1; if the middle control still matches it there, the line-position family of explanations closes. A second break: swap in a first-token control (the line's own initial token recurring as a later initial), which this run did not test.

No imagined readings are offered in this attack.
