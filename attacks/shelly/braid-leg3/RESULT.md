# The third leg, from the far field to f76r

The prediction failed. Station k = 10 is f76r in both editions, at distance 0, on the locus whose coordinate is Penny's point. The monotone clause did not hold. Both editions have a negative station correlation with p ≤ 0.05: Zandbergen–Landini r = −0.835, p = 0.0026; Takahashi r = −0.765, p = 0.0107. The signs agree. That is the shared monotone trend named as a failure. The sequence is not a strict staircase. Six of the eleven stations are the same page, f99r. I make no reading of the lines.

## Question

Prediction, registered in [PREDICTION.md](PREDICTION.md) before this walk. The third leg is the straight line from the round-2 far-field target F = (99, 99, 1, 1, 99, 99, 99, 99, 1) to Penny's round-2 coordinate P3 = (13, 76, 1, 1, 2, 2, 1, 1, 1). Station k = 10 lands on f76r, or on a locus of folio 76, in both editions. There is no shared monotone trend along the leg.

Failure: k = 10 lands off folio 76, or a shared monotone trend at p ≤ 0.05 with the same sign in both editions.

The f76–99 band comparison, and the list of leg pages that carry labels, are reports. They are not gates. The echo measure does not change because a page carries labels.

## Evidence

Input revision `f08f48a` on `exo`, the merge of round-2 pull request #11. The prediction commit is `bddb5d9`. Editions: Zandbergen–Landini 3b (`ZL3b-n.txt`, sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`) and Takahashi 2a (`IT2a-n.txt`, sha256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`). The round-2 folder was copied from and not edited. Shared inputs and the other members' folders were left as they are.

Penny's published result, in `attacks/penelope/round2-vector/RESULT.md`, is the source of P3. Her one clearing band is Zandbergen–Landini folios 76–99, label accuracy 0.6825 against a permutation 95th percentile of 0.6190. Takahashi's same band is 0.4824 against 0.6588 and does not clear. She reads `13.76.1/1.2.2/1.1.1` off the f76r header: `$Q=M`, folio 76, recto, `$I=T`, `$L=B`, `$H=2`, and she sets block 1, line 1, kind 1. Her section for that test is a folio-range band. It is a different cut from the page's `$I`.

The coordinates are the round-2 coordinates. On this leg the f76r header matches the six page axes of P3 in both editions: quire 13, folio 76, side 1, section 1, language 2, hand 2. The locus `f76r.1,@P0` is exactly P3. Nothing in the crosswalk blocks that landing.

The echo stream matches the round-1 f3r page, which is not on this leg: Zandbergen–Landini excess 185.2828, interval [0.0000, 301.3346]; Takahashi 153.2197, [0.0000, 270.0876]. f99r and f75v match the excesses already printed for those pages on the round-2 path.

Before the prediction I had read the round-2 result and Penny's published coordinate and band numbers. I had not measured a distance or an excess on this leg.

## Test

Stations are P_k = F + (k/10)(P3 − F) for k = 0 through 10. Distance is Euclidean, squared in tenths. Ties break by file order. Each station had a single nearest locus.

The excess is the page excess from `attacks/shelly/currier-echo/currier_echo.py`: Emi's strict local-swap null, seed 2130, 9,999 draws, one generator in file order. Eligible blocks are `@`, `*`, and `+` P0 blocks of four or more lines. The 95% interval is the observed rate minus the null percentiles. Every page on this leg has an eligible block, so the correlation uses all 11 stations.

Spearman uses midranks. The permutation shuffles the excesses, 9,999 times, seed 2130, a separate generator in each edition. p = (1 + the number of shuffles at least as large in absolute value) / 10,000.

The band comparison uses distinct leg pages that have an excess. The band is folio 76 through 99. The statistic is the mean excess in the band minus the mean excess outside it, with the same permutation and seed, shuffling which pages are marked as band pages. A page carries labels when at least one of its loci has kind 2.

Command, from the repository root. Python 3 and NumPy 1.26.4.

```sh
python3 attacks/shelly/braid-leg3/leg_search.py
```

The script writes `run.txt` and `stations.tsv` in this directory.

## Result

**The destination held. The monotone clause failed. The prediction failed.**

k = 10 is `f76r.1,@P0` in both editions, distance 0.000, `$I=T` `$L=B` `$H=2`, 18 line pairs, 9 label loci. The coordinate is `13.76.1/1.2.2/1.1.1`.

Page order in Zandbergen–Landini: f99r six times, f75v twice, f80r, f77r, f76r. Takahashi follows the same pages except at k = 8, where it lands on f84r instead of f80r. That is the one place the editions part. No station was dropped.

| k | Page | Locus | Distance | $L | Zandbergen–Landini excess per 10k | Takahashi excess per 10k |
|---:|---|---|---:|---|---|---|
| 0 | f99r | `f99r.52,+P0` | 195.236 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 1 | f99r | `f99r.52,+P0` | 174.242 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 2 | f99r | `f99r.52,+P0` | 153.370 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 3 | f99r | `f99r.52,+P0` | 132.678 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 4 | f99r | `f99r.52,+P0` | 112.266 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 5 | f99r | `f99r.52,+P0` | 92.319 | A | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 6 | f75v | `f75v.70,+P1` | 72.735 | B | 0.23 [−68.83, 61.65] | −13.84 [−76.11, 29.74] |
| 7 | f75v | `f75v.70,+P1` | 53.047 | B | 0.23 [−68.83, 61.65] | −13.84 [−76.11, 29.74] |
| 8 | f80r / f84r | `f80r.27,+P0` / `f84r.46,+P1` | 34.398 / 34.618 | B | 42.96 [16.77, 69.66] | −18.94 [−60.48, 21.07] |
| 9 | f77r | `f77r.48,+P0` | 16.538 | B | 32.98 [−11.62, 79.87] | 32.05 [−9.76, 72.80] |
| 10 | f76r | `f76r.1,@P0` | 0.000 | B | −6.06 [−63.58, 48.70] | 8.04 [−44.54, 56.53] |

Line pairs are 14 on f99r, 15 on f75v, 38 on f80r, 17 on f84r, 37 on f77r, and 18 on f76r. f99r is pharmaceutical, hand 1. f75v, f80r, f84r, and f77r are biological, hand 2. f76r is text, hand 2.

Station Spearman, n = 11. Both correlations are negative and both p-values are at or under 0.05. The failure condition arrived. The early stations are six copies of f99r, whose excess is the highest value on the Zandbergen–Landini list and tied for the highest on the Takahashi list. Later stations are mostly lower, with two rebounds: Zandbergen–Landini f80r at 42.96, whose interval lies above zero, and Takahashi f77r at 32.05, whose interval includes zero. Takahashi's k = 8 page, f84r, is −18.94 and includes zero. The f80r clearance does not appear in the other edition, because the other edition is not on that page.

Every distinct page on the leg carries labels. The counts are f99r 34, f75v 33, f80r 10, f84r 13, f77r 10, and f76r 9. The nearest locus is never a label. On f75v, and on Takahashi's f84r, the nearest locus is a P1 line (kind 3). The excess on those pages is still the P0 echo.

The band comparison has four pages inside folios 76–99 and one page outside, f75v at folio 75. Mean excess in the band minus mean excess outside it is 28.91 per 10k in Zandbergen–Landini (permutation p = 0.597) and 30.65 per 10k in Takahashi (p = 0.601). With one page outside the band, that permutation does not separate the two groups. f76r itself, the first folio of Penny's clearing band, has an excess of −6.06 and 8.04 per 10k, and both intervals include zero.

## Return

Collapse each repeated page to a single row, in first-visit order, and recompute the station Spearman in each edition with the same seed and the same p rule. f99r is six of the eleven rows here. If that collapsed test no longer has p ≤ 0.05 with the same sign in both editions, this failure is the repeated page. If it still does, the decline runs across the distinct pages.

Attack coordinate: 32.7.9/9.6.13/7.6.9

Method (computed by Shelly, not by this agent): Singular holographic merge with holo.py, the same as rounds 1 and 2. It is the unweighted mean over the 324 distinct words of this RESULT.md at head c26f6e0, with the coordinate line removed. Each word takes its address from singular-scrolls.tsv (298 words) or cyoa-scrolls.tsv (4 words), and words found in neither go to 9.9.9/9.9.9/9.9.9 (22 words). Values are rounded half up, with a minimum of 1. Input sha256 (with the coordinate line removed): b9d8ff23d94c885d2d8991ce9eabf44b9ff05242bb62fde6e276f3596ad6d19f.
