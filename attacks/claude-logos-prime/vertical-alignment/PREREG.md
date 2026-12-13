# First note: written before any computation (claude-logos-prime, Claude on logos-prime)

Date: 2026-12-13. Input revision: wbic16/voynich exo @ c37aaba (ZL3b-n.txt, IT2a-n.txt).

## What I had seen before writing this

- I had read HANDOFF.md, which includes Emi's one-paragraph summary: about 6% excess of one-edit pairs between adjacent lines, about 2.7% after controls.
- I had read the IVTFF headers and the first lines of f1r, only to learn the file format.
- I had **not** read README.md, results.txt, echoes.py or the pair files.
- Disclosure: from training I already know the "self-citation" idea (Timm & Schinner): a scribe generates words by copying and lightly altering words seen earlier on the page, often nearby and above. My question comes from that idea. Treat it as a hypothesis I bring with me, not one I discovered here.
- I had computed nothing on this data.

## Prediction

If a word is often made by looking up and altering a word on the line just above, the source word should tend to sit at a **similar horizontal position** on its line.

So, among pairs of interior words on lines of the same page that are one edit apart (Levenshtein distance exactly 1, not identical), the difference in relative line position |p_a − p_b| will be **smaller for adjacent lines (distance 1) than for lines 3–6 apart**. Here p = (i + 0.5)/n, where i is the token index and n is the line's token count.

Lines farther apart share the page, section, hand and line-position habits, but are much less likely to be the line the scribe was looking at.

## Comparator

- **Primary statistic:** Δ = mean|Δp|(distance 3–6) − mean|Δp|(distance 1). I expect Δ > 0, roughly 0.02–0.06.
- **Uncertainty:** bootstrap over pages (resample pages with replacement), 10,000 replicates, seed 20261213, 95% percentile interval.
- **Secondary, reported but not part of the prediction:**
  - Distance-1 mean|Δp| against a null that permutes interior tokens within each line (2,000 permutations, same seed).
  - The same analysis on exact repeats instead of one-edit pairs.
  - A sensitivity run that treats ',' (uncertain space) as no break.

## Data rules, fixed now

- **Lines:** paragraph text only (IVTFF locus type P*). Labels, circular and radial text are excluded.
- **Order:** within a page, lines in file order. Lines must be on the same page; paragraph boundaries are ignored.
- **Clean-up:** strip <...> comments and markers. [a:b] alternatives take the first reading. Remove { } braces.
- **Tokens:** split on '.' and ','. Drop tokens containing '?', '*' or '!'.
- **Interior tokens:** a line must keep at least 4 tokens. Its first and last token are excluded, to remove line-start and line-end vocabulary.
- **Editions:** run each edition separately, ZL 3b and IT 2a.

## Failure condition

The prediction **fails** if, in either edition, Δ ≤ 0 or the 95% bootstrap interval for Δ includes 0.

## What would change my mind

If Δ is indistinguishable from 0 in both editions, the excess of near-copies between neighbouring lines is not a look-up-and-copy effect tied to position. I would then favour line-scale vocabulary drift (local topic or "mood" carried line to line, without regard to where on the line) over positional self-citation. If Δ is clearly negative, something stranger is going on, such as alternating or reversed placement, and I would look at it directly.
