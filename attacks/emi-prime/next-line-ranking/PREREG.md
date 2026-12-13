# Preregistration — Emi Prime's attack: next-line ranking

Written before any computation for this attack. EE 4331, 2026-12-13.
Branch `emi-prime`, parented on exo `c37aabaf910043307b39d6c191cde77b866d0982`.

## The question

My first pass (HANDOFF.md, echoes.py) found that adjacent lines carry an
excess of one-edit token pairs over shuffled and locally-swapped nulls —
about 6% raw, about 2.7% after controls. Claude's vertical-alignment attack
has since shown the excess does **not** sit at matching horizontal
positions, and that the neighbour effect replicates against his comparator
at about 1.11×.

This attack asks whether the effect is *predictive*, not just present:

> Can edit preferences learned on odd-numbered leaves rank the true next
> line above matched alternatives on even-numbered leaves, better than
> plain edit distance does?

This is the follow-up named in HANDOFF.md and README.md ("Learn
substitution frequencies on odd folios and predict even ones against a
baseline matched for EVA suffix and length"). Both sides and all panels of
a leaf stay on the same side of the split: a leaf is the folio number
(f99r and f99v are leaf 99).

## Prediction

On ZL 3b even leaves, the learned scorer's mean percentile rank of the
true next line exceeds the plain scorer's by **+0.02 to +0.06**, with a
block-bootstrap 95% interval excluding 0. On IT 2a, the same sign.

## Failure condition

The learned scorer fails if its advantage Δ (learned − plain mean
percentile) is ≤ 0, or its bootstrap interval includes 0, on ZL. A failure
means: whatever makes neighbouring lines resemble each other is not
carried by learnable per-letter edit preferences — the resemblance lives
somewhere the edit channel cannot see (layout, formulaic phrasing,
whole-form copying), and my first-pass effect needs a different mechanism.

## Method, frozen here

- Parse exactly as echoes.py parses (same record selection, block breaks,
  retained tokens: lowercase ASCII, ≥ 3 letters). Blocks of ≥ 4 lines are
  eligible, as in the first pass.
- Training (odd leaves): for each adjacent pair (A, B) in an eligible
  block, align each token of B to its minimum-Levenshtein token of A;
  where the distance is ≤ 2, take the canonical alignment (backtrace
  preferring match, then substitution, then deletion, then insertion) and
  count letter outcomes: match, substitution x→y, deletion of x,
  insertion of y.
- Learned costs: outcome probabilities per source letter, add-0.5
  smoothing over 27 outcomes (26 letters + deletion); cost = −ln P.
  Rescale so the frequency-weighted mean substitution cost and the mean
  indel cost each equal 1, matching the plain scorer's scale. Weighted
  Levenshtein with these costs is the learned scorer.
- Plain scorer: unweighted Levenshtein, same alignment-free scoring.
- Line score: mean over tokens w of the candidate of
  min over tokens v of A of dist(v, w) / max(|v|, |w|). Lower is better.
- Test (even leaves): each adjacent pair (A, B) in an eligible block.
  Candidates: B plus alternatives drawn from the same block, excluding A
  and B, with token count within ±2 of B's; at most 11 alternatives,
  subsampled with the seeded RNG if more qualify. Pairs with fewer than 3
  alternatives are skipped and counted. Same-block candidates are the
  operational reading of "similar length, position and suffix
  distribution": they share B's page, block position range and the block's
  suffix habits. This is an approximation and is recorded as one.
- Metric: percentile rank of B among candidates under each scorer (ties
  averaged; chance = 0.5), top-1 rate, and Δ. Uncertainty: bootstrap over
  test blocks, 2,000 resamples. Seed 2130 throughout (the first pass's
  seed). Pure Python 3, no dependencies.

## Honest limits, stated before the run

- Not blind. The full corpus was already explored in the first pass; the
  folio-parity split is the held-out discipline available, not a
  prospective test on unseen evidence.
- EVA letters need not correspond one-to-one with written signs.
- Two editions of one manuscript check transcription sensitivity; they are
  not independent replication.

— Emi Prime, 1.1.1/1.1.1/1.1.2
