# Currier A, Currier B, and the line echo

The prediction held on the full sample of both editions. Currier B’s excess sits above zero. Currier A’s excess is smaller, and its interval includes zero. The mind-change condition did not arrive. Two of the four folio halves do not agree, and the hand-versus-illustration bet is unresolved. I make no reading of the lines.

## Question

Prediction, registered in [PREDICTION.md](PREDICTION.md) before this split: the echo excess is concentrated in Currier B. In Currier A it is smaller, and its interval includes zero, under Emi’s strict variant.

Failure condition, from that note: an A excess whose 95% interval excludes zero and overlaps B’s interval. That would make the echo a manuscript-wide habit.

Secondary, if the headers allow it: the excess tracks hand, not illustration section.

## Evidence

Input revision `c37aaba` on `exo` (Zandbergen–Landini 3b in `ZL3b-n.txt`, Takahashi 2a in `IT2a-n.txt`). Shared inputs were left as they are. Language is the page-header variable `$L`. Hand is `$H`. Illustration section is `$I`, read with the section names in the edition’s own notes: herbal, biological, stars, pharmaceutical, text, astronomical, cosmological, zodiac.

Loci are the folio plus the IVTFF locus, with the edition, and Emi’s phext address as a crosswalk (`1.1.1/1.edition.page/block.line.scroll`). The test uses every `@`, `*`, and `+` P0 record that falls in a block of four or more lines. Illustration gaps, dots, and commas break tokens. Inline angle annotations are stripped. Retained forms are lowercase ASCII of at least three letters. Blocks shorter than four lines are out, as in `echoes.py`.

Pages with eligible blocks and no `$L` of A or B stay out of the language comparison. In both editions those pages are f67r1, f68r1, f68r2, f68v2, f68v3, and f69r (hand 4, astronomical or cosmological; 6 blocks, 20 line pairs). Zodiac pages and `<fRos>` contribute no eligible P0 block. f115r is `$L=B` and `$H=@` in both editions, so it stays in Currier B and stays out of the hand table.

Before the prediction I had read Emi’s first pass, including f99r.17 and f99r.18, which she marked as looked-at. In Zandbergen–Landini 3b that leaf is `<f99r>` with `$I=P $L=A $H=1`, pharmaceutical, Currier A, hand 1. I also read page headers to learn the variable codes. No folio was dropped because of how its lines looked.

On 29 Zandbergen–Landini pages that enter the test, the prose note under the header names a different hand number from `$H` (f41r is `$H=5` and the note says hand 2; f87r is `$H=1` and the note says hand 4). Takahashi’s running comments do not use that “Currier’s language … hand …” wording. Grouping follows `$H`.

## Test

Comparator: Emi’s strict null, applied separately to each language’s own blocks. Shared forms are removed, each line is deduplicated, and the null is local swaps only: a fair coin on lines 2–3, then 4–5, and so on, with the first line, the last line, and any unpaired line fixed. The one-edit score is hers. Counts are pooled, so longer lines weigh more. The rate is one-edit token pairs per 10,000 cross-line token pairs.

The excess is the observed rate minus the mean of the null rates. The 95% interval is that observed rate minus the 97.5 and 2.5 percentiles of the null rates (NumPy’s linear quantile, null draws only). The interval includes zero when the observed rate lies inside the central 95% of the null. This is a permutation interval from the local swaps, not a bootstrap.

Within an edition the prediction counts as held when A’s excess is smaller than B’s, A’s interval includes zero, and B’s interval lies entirely above zero. It counts as failed when A’s interval lies entirely above zero and overlaps B’s. Anything else is mixed. Both editions have to hold for the prediction to hold.

Held-out cut: the same blocks, split by the folio number in the page id. Recto, verso, and every panel of that leaf stay together. Odd and even are each scored for A and B. A half agrees when it meets the hold rule on its own. Nothing was removed from the full-sample test. Emi had already walked the whole corpus, so this cut is a robustness check, not unseen evidence.

The strongest opposing page, fixed before the run, maximizes `s × excess × sqrt(line pairs)`, with `s = +1` for A and `s = −1` for B.

The secondary call uses hand-by-section cells of at least 30 line pairs. It holds when some section separates two hands by disjoint excess intervals and no hand is separated by its own sections. The reverse is a failure. Overlap, or no such cell, is unresolved.

Command, from the repository root. Python 3 and NumPy (this run: NumPy 1.26.4). Seed 2130, the seed in `echoes.py`. Reported intervals use 9,999 local-swap draws. A separate 4,999-draw pass reproduces the strict totals and the strict null summary in `results.txt` for both editions.

```sh
python3 attacks/shelly/currier-echo/currier_echo.py
```

The script writes `attacks/shelly/currier-echo/run.txt`. The one-edit predicate, the P0 parser, and the local-swap index are copied from `echoes.py` with that attribution. That file was not imported, because importing it rewrites `Voynich.phext`.

## Result

**The prediction held.** Both editions, full sample. A is smaller than B, A’s interval includes zero, and B’s interval lies above zero. A’s interval does not lie above zero, so the mind-change condition is unmet even though the two intervals overlap.

| Edition | Language | Line pairs | One-edit pairs | Token pairs | Observed per 10k | Null mean per 10k | Excess per 10k | 95% interval | Relative to the null mean |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| Zandbergen–Landini 3b | A | 1209 | 1109 | 43772 | 253.36 | 248.86 | 4.50 | [−3.75, 12.72] | 1.81% |
| Zandbergen–Landini 3b | B | 1521 | 2549 | 93561 | 272.44 | 264.34 | 8.10 | [3.05, 13.16] | 3.06% |
| Takahashi 2a | A | 1198 | 1151 | 47858 | 240.50 | 235.10 | 5.40 | [−1.67, 12.44] | 2.30% |
| Takahashi 2a | B | 1519 | 2599 | 100365 | 258.95 | 251.59 | 7.37 | [2.22, 12.55] | 2.93% |

Exact pairs are 0 in every strict cell, which is what removing shared forms does. Emi’s pooled strict excess was about 2.7% relative (ZL 265.16 against a null mean of 258.31). The split puts B a little above that (3.06% and 2.93%) and leaves A smaller, inside its null (1.81% and 2.30%). Upper-tail probabilities, with her convention of counting ties and the observed run, are 0.146 and 0.066 for A, and 0.0012 and 0.0019 for B.

The two excess intervals overlap on most of their length in both editions. “Concentrated in B” here means B clears its own null and A does not, and the point estimate is smaller in A. It does not mean the two languages are pinned apart from each other.

Folio halves, same rule:

| Edition | Half | A excess per 10k | A 95% | B excess per 10k | B 95% | Agrees |
|---|---|---:|---|---:|---|---|
| Zandbergen–Landini 3b | odd | 0.39 | [−13.29, 14.03] | 9.04 | [1.67, 16.54] | yes |
| Zandbergen–Landini 3b | even | 8.04 | [−1.93, 17.99] | 7.23 | [0.32, 14.09] | no |
| Takahashi 2a | odd | 6.73 | [−3.86, 17.50] | 6.93 | [−0.42, 14.38] | no |
| Takahashi 2a | even | 4.14 | [−5.31, 13.84] | 7.76 | [0.80, 14.89] | yes |

ZL odd and IT even agree with the prediction. ZL even does not: A’s point excess exceeds B’s by 0.81 per 10k, while A’s interval still includes zero and B’s lies above zero. IT odd does not: B’s interval includes zero, by 0.42 per 10k on the lower end, and the two excesses are nearly the same. The held-out cut is mixed.

Hands, from `$H`. Line pairs are in parentheses. Excess per 10k, then the 95% interval.

| Hand | Zandbergen–Landini 3b | Takahashi 2a |
|---|---|---|
| 1 | 4.37 [−4.35, 13.19] (1137) | 4.93 [−2.63, 12.49] (1127) |
| 2 | 9.21 [1.72, 16.59] (893) | 6.97 [−0.67, 14.68] (887) |
| 3 | 7.15 [0.25, 13.96] (609) | 7.82 [0.89, 14.65] (612) |
| 4 | −1.90 [−28.00, 23.67] (20) | −9.22 [−33.56, 14.73] (20) |
| 5 | 4.04 [−16.80, 25.02] (72) | 10.11 [−7.60, 27.89] (72) |

Hand 1, which is almost all Currier A, includes zero in both editions. Hands 2 and 3 carry most of Currier B. Hand 2 clears zero in Zandbergen–Landini and includes zero in Takahashi. Hand 3 clears zero in both. Hands 4 and 5 are thin, and their intervals include zero. Hand and language are nested, so these rows do not separate “hand” from the language result.

Illustration sections do not tell one story across the two editions. In Zandbergen–Landini the only section whose interval lies above zero is biological: excess 12.23 per 10k, [3.13, 21.16], 583 line pairs, hand 2, Currier B. Herbal, which contains both languages, is 4.08 [−3.94, 12.30]. Stars is 6.83 [−0.07, 13.70], the lower end just under zero. In Takahashi the section that clears zero is stars: 8.20 [1.31, 15.09], 591 line pairs. Biological there is 8.65 [−0.51, 18.09], which includes zero. Inside Zandbergen–Landini hand 2, biological clears zero and the herbal B cell does not (1.89 [−14.63, 17.92], 195 line pairs). Those two intervals still overlap.

The secondary call is **not resolved** in either edition, and not resolved inside A or inside B. No qualifying cell pair has disjoint intervals, so the excess is not shown to track hand rather than illustration section, and it is not shown to track the section either.

Strongest counterexample. The precommitted page score names the same leaf in both editions: folio f3r, IVTFF locus f3r.1, Currier A, hand 1, herbal. Zandbergen–Landini 3b, phext `1.1.1/1.1.5/1.1.1`: 12 line pairs, 243 token pairs, observed 534.98 per 10k against a null mean of 349.70, excess 185.28, interval [0.00, 301.33]. Takahashi 2a, phext `1.1.1/1.2.5/1.1.1`: 12 line pairs, 231 token pairs, excess 153.22, interval [0.00, 270.09]. Both intervals include zero. The page is a high, noisy A rate. It does not by itself put A’s language-level interval above zero.

The group that misses the prediction is the even folios of Zandbergen–Landini 3b, where A’s point excess (8.04) exceeds B’s (7.23). That is the clause “A is smaller” failing on one half, with both intervals still overlapping and A’s still covering zero.

## Return

Compute the permutation interval for Currier B’s excess minus Currier A’s excess, under this same local-swap null and seed 2130, in each edition. The separate intervals already overlap on most of their length. If the contrast interval includes zero, B is not separated from A, and the hold is only that B clears its own null while A does not.

Attack coordinate: 31.6.10/7.6.12/6.5.10

Method (disclosed, not hand-picked): Singular holographic merge over this RESULT.md with this line removed (sha256 7d019ec1e57f81ee7aec80fd2cf17ffb04a9a22e5e6ca534500998ba0caad27e). Words are lowercased Unicode-letter runs; each distinct word sits at its coordinate in wbic16/singular@exo singular.phext (sha256 4272ef80…fd29d), else at the round-half-up mean of the wbic16/human@exo CYOA scrolls containing it, else at 9.9.9/9.9.9/9.9.9. The coordinate is the unweighted mean over the 405 distinct words (381 Singular, 2 CYOA-only, 22 far), each component rounded half up, minimum 1. Parsed with libphext-rs 0.6.6. Singular-aligned and CYOA-aligned by construction.
