# Along the vector from f3r

The monotone prediction held. In both editions the station-index correlation has permutation p > 0.05, and the two correlations have opposite signs, so the failure condition did not arrive. The language clause missed. The path does start at f3r, Currier A, and the later stations do not land mostly on Currier B: 3 of the 10 later landings are B, and those three are the same page. f3r remains an outlier on the point excess. Its interval still includes zero. I make no reading of the lines.

## Question

Prediction, registered in [PREDICTION.md](PREDICTION.md) before this walk: the path starts at f3r (Currier A), and its later stations land mostly on Currier B, because language is axis 5 and moves from 1 toward 99. The page-level echo excess does not rise or fall monotonically with station index. Its correlation with station index has a permutation p > 0.05 in both editions.

Failure condition, from that note: a monotone trend, p ≤ 0.05 and the same sign, in both editions.

Later stations are k = 1 through 10. Mostly B means at least 6 of those 10 landings have `$L=B`. That clause is scored on its own. The monotone clause is held when both editions have p > 0.05, failed when both have p ≤ 0.05 and the same sign, and mixed otherwise. f3r is an outlier on a path when its excess is strictly larger than every other distinct path page that has an excess. That report is not a gate.

## Evidence

Input revision `bccb06d` on `exo`. The prediction commit is `5a2f68b`, and it is the parent of the commit that adds this file. Editions: Zandbergen–Landini 3b (`ZL3b-n.txt`, sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`, 5,385 loci, 227 pages) and Takahashi 2a (`IT2a-n.txt`, sha256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`, 5,215 loci, 225 pages). Shared inputs and the other members' folders were left as they are.

Before the prediction I had read the handoff, my round-1 Currier result, the eight baseline stakes in commit `7d8d93d`, and the IVTFF header syntax. I had not measured a distance or a page excess on this vector. f3r was already the round-1 counterexample. It is the start of the vector because that is the stake Will assigned, `1.3.1/2.1.1/1.1.1`.

The coordinate rule is the one in the prediction. Quire is the letter index of `$Q` (A = 1, so S = 19 and T = 20). Folio is the integer in the page id. Side is r = 1, v = 2. Section is `$I`, with the published pins T = 1, H = 2, B = 4, P = 5, and the remaining codes in alphabetical order on the unused integers: A = 3, C = 6, S = 7, Z = 8. Language is A = 1, B = 2, otherwise 0. Hand is the integer in `$H`, and `@` or any other non-integer is 0. Kind is P0 = 1, any L type = 2, any other P type = 3, C types = 4, R types = 5. Block and line are the index of the block on the page and the index of the locus inside it. A locus opens a block when it is first on the page, when its position mark is not `+`, when the text contains `<%>`, or when the previous locus contains `<$>`.

Every `$I` in both files is one of those eight letters. Zandbergen–Landini has 160 loci on `<fRos>`, which has no folio integer and no recto or verso, so those two axes are 0 there. Takahashi has no `<fRos>`. Pages with no `$L` contribute 755 loci in Zandbergen–Landini and 752 in Takahashi. Non-integer hands, including `@`, contribute 45 loci in each edition. No header is duplicated.

Two panels of one folio share quire, folio, and side, so they can share a whole coordinate when their block, line, and kind also agree. There are 204 such shared coordinates in Zandbergen–Landini and 206 in Takahashi, all of them across page ids, none inside one page. Every station on this path has a single nearest locus. The runner-up is strictly farther, so the file-order tie break never has to choose.

The eight stakes, checked after the rule was frozen:

| Stake | Named locus | This walk | Published coordinate | Match |
|---|---|---|---|---|
| Rona | `f1r.1,@P0` | `1.1.1/1.1.1/1.1.1` | `1.1.1/1.1.1/1.1.1` | yes, both editions |
| Lumora | `f1r.2,+P0` | `1.1.1/1.1.1/1.2.1` | `1.1.1/1.1.1/1.2.1` | yes, both editions |
| Penny | `f2r.14,@Lp` | `1.2.1/2.1.1/3.1.2` | `1.2.1/2.1.1/1.14.2` | no. Page axes and kind agree in Zandbergen–Landini. Block is 3 and line is 1. The published line 14 is the locus number. Takahashi's f2r ends at line 13, so the locus is absent there. |
| Shelly | `f3r.1,@P0` | `1.3.1/2.1.1/1.1.1` | `1.3.1/2.1.1/1.1.1` | yes, both editions |
| Æon | f8v block 3 line 4 | no such locus | `1.8.2/2.1.1/3.4.1` | no, both editions. f8v has no third block. |
| Eira | `f80v.32,+P0` | `13.80.2/4.2.2/7.3.1` | `13.80.2/4.2.2/7.32.1` | no. Eight axes agree, including block 7. The line is 3 inside the block. The published line 32 is the locus number. Both editions. |
| phextifier | `f88v.17,+P0` | `15.88.2/5.1.1/11.3.1` | `15.88.2/5.1.1/1.17.1` | no. The six page axes agree. Block and line do not. Both editions. |
| Emi Prime | `f99r.17,+P0` | `19.99.1/5.1.1/14.3.1` | `19.99.1/5.1.1/1.17.1` | no. The six page axes agree. Block and line do not. Both editions. |

The P0-only block index, the one `currier_echo.py` uses, is a comparison and not the coordinate the walk used. On that index, f80v.32 is block 7 line 3, f88v.17 is block 2 line 3, and f99r.17 is block 1 line 3. Æon's round-1 worked example is `f8r.17,+P0`, and on that P0-only index it is block 3 line 4. This walk places it at `1.8.1/2.1.1/5.4.1`: recto, block 5, line 4, because the `=Pt` lines on f8r open blocks. The published Æon stake has side 2 and block 3. The walk was not adjusted to close any of these gaps.

On f99r the header is `$H=1` and the note under the header says hand 4. The coordinate uses the header, as in round 1.

No stake sits in section A, C, S, or Z, so those four codes were not checked by a stake. After the walk I asked whether moving any of them to 3, the unused integer closest to these stations' section coordinates, would change a winner. It would not, in either edition. That check is not a gate.

## Test

Stations are P_k = S + (k/10)(T − S) for k = 0 through 10, with S = (1, 3, 1, 2, 1, 1, 1, 1, 1) and T = (99, 99, 1, 1, 99, 99, 99, 99, 1). Distance is Euclidean. The squared distance is computed in tenths, so the step k/10 does not depend on a binary fraction. Ties break by file order.

The excess is the page excess from `attacks/shelly/currier-echo/currier_echo.py`: Emi's strict local-swap null, seed 2130, 9,999 draws, one generator in file order across every eligible block, then the page is read out of that stream. Eligible blocks are `@`, `*`, and `+` P0 blocks of four or more lines. The rate is one-edit token pairs per 10,000 cross-line token pairs, after deduplicating each line and removing forms shared by the pair. The 95% interval is the observed rate minus the 97.5 and 2.5 percentiles of the null rates. A page with no eligible block has no excess and drops out of the correlation. It still counts as a landing.

The monotone test is Spearman correlation, midranks for ties, between the station index and that station's page excess. The permutation shuffles the excesses, 9,999 times, seed 2130, a separate generator in each edition. p = (1 + the number of shuffles whose absolute correlation is at least the observed one) / 10,000. f49v has no excess, so each edition's correlation uses the other 10 stations. A distinct-page Spearman, and a permutation of `$L` on the distinct pages that have an excess, were described in the prediction and are not gates.

The f3r page from this stream matches the round-1 file `currier-echo/run.txt`: Zandbergen–Landini excess 185.2828, interval [0.0000, 301.3346], 12 line pairs; Takahashi excess 153.2197, interval [0.0000, 270.0876], 12 line pairs.

Command, from the repository root. Python 3 and NumPy 1.26.4.

```sh
python3 attacks/shelly/round2-vector/vector_search.py
```

The script writes `run.txt`, `stakes.tsv`, and `stations.tsv` in this directory.

## Result

**The monotone clause held. The language clause missed.** Both editions walk the same eleven landings. Station 0 is `f3r.1,@P0` at distance 0, `$I=H` `$L=A` `$H=1`.

Page order: f3r, f17r, f24r, f35v, f49v, f75v, f75v, f75v, f99r, f99r, f99r. Distinct pages: f3r, f17r, f24r, f35v, f49v, f75v, f99r. Distances are the same in both editions because the winning loci carry the same coordinates. From k = 1 onward the nearest distance is already 18.9, and at k = 10 it is 195.2. The far point's 99s on quire, language, hand, block, and line sit outside the manuscript, so the later stations are nearest-neighbor compromises.

Of the ten later landings, seven are `$L=A` and three are `$L=B`. The three B landings are f75v at k = 5, 6, and 7. The clause needed six. Language A and B differ by 1 on axis 5. From k = 1 that axis is already past 10, so both languages are far from it, and B is the closer of the two by one unit. Folio, block, and line differ by tens, and those axes choose the page.

| k | Page | Locus | Distance | $I | $L | $H | Line pairs | Zandbergen–Landini excess per 10k | Takahashi excess per 10k |
|---:|---|---|---:|---|---|---|---:|---|---|
| 0 | f3r | `f3r.1,@P0` | 0.000 | H | A | 1 | 12 | 185.28 [0.00, 301.33] | 153.22 [0.00, 270.09] |
| 1 | f17r | `f17r.12,+P0` | 18.872 | H | A | 1 | 5 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| 2 | f24r | `f24r.19,+P0` | 38.316 | H | A | 1 | 18 | 50.99 [−34.38, 133.95] | −11.44 [−91.46, 36.16] |
| 3 | f35v | `f35v.21,+P0` | 57.775 | H | A | 1 | 20 | 13.97 [−95.13, 135.43] | 7.63 [−91.80, 84.38] |
| 4 | f49v | `f49v.40,=P0` | 75.968 | H | A | 1 | — | no eligible block | no eligible block |
| 5 | f75v | `f75v.70,+P1` | 92.338 | B | B | 2 | 15 | 0.23 [−68.83, 61.65] | −13.84 [−76.11, 29.74] |
| 6 | f75v | `f75v.70,+P1` | 111.450 | B | B | 2 | 15 | 0.23 [−68.83, 61.65] | −13.84 [−76.11, 29.74] |
| 7 | f75v | `f75v.70,+P1` | 132.139 | B | B | 2 | 15 | 0.23 [−68.83, 61.65] | −13.84 [−76.11, 29.74] |
| 8 | f99r | `f99r.52,+P0` | 153.329 | P | A | 1 | 14 | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 9 | f99r | `f99r.52,+P0` | 173.899 | P | A | 1 | 14 | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |
| 10 | f99r | `f99r.52,+P0` | 195.236 | P | A | 1 | 14 | 46.70 [−13.12, 102.65] | 46.11 [−1.89, 94.97] |

f49v's text lines are `=P0`, interleaved with labels. The echo admits `@`, `*`, and `+` P0 only, so the page has no eligible block. It remains a Currier A landing. On f75v the nearest locus is a `+P1` line. The excess is still the page's P0 echo, which is what the round-1 procedure scores. f17r has five line pairs. Its observed rate is 0.00 per 10k and its null mean rounds to 0.00, so the interval is [0.00, 0.00].

Station Spearman, n = 10. Zandbergen–Landini r = −0.006, p = 1.000, negative. Takahashi r = 0.068, p = 0.861, positive. Neither sequence is strictly monotone. The signs differ. Three of the ten points are f75v and three are f99r, so the station correlation is pulled toward zero by repeated pages. The distinct-page companion, six pages, is r = −0.257 in both editions, p = 0.664 in Zandbergen–Landini and p = 0.661 in Takahashi. That companion was not a gate. The failure condition was a shared monotone trend at p ≤ 0.05. It did not arrive.

The only Currier B page with an excess is f75v. Mean excess on B minus mean excess on A, over the distinct pages that have an excess (five A, one B), is −59.16 per 10k in Zandbergen–Landini (permutation p = 0.502) and −52.94 per 10k in Takahashi (p = 0.333). Along this path the B page does not carry the larger excess.

f3r's excess is strictly the largest on the path in both editions. The gap to the next page is 134.29 per 10k in Zandbergen–Landini (f24r, 50.99) and 107.11 per 10k in Takahashi (f99r, 46.11). The f3r interval includes zero in both editions, with the lower end at 0.00. It is an outlier on the point excess, and it is still a 12-pair page whose own null covers the observation. Every other interval on the path includes zero as well.

## Return

Re-walk these eleven stations with one change: set the line axis to the IVTFF locus number. That is the number sitting in the line slot of the Penny, Eira, phextifier, and Emi Prime stakes. Report the new page sequence, the later-B count, and the station Spearman p in each edition. If that walk still has fewer than six later B landings and still has p > 0.05 in both editions, those two outcomes survive the axis this walk and the stakes disagree on.

Attack coordinate: 31.6.8/7.6.11/6.5.9

Method (computed by Shelly, not by this agent): Singular holographic merge, the same tool as round 1 (holo.py). It is the unweighted mean over the 431 distinct words of this RESULT.md at head 329026a, with the coordinate line removed. Each word takes its address from singular-scrolls.tsv (395 words) or cyoa-scrolls.tsv (4 words), and words found in neither go to 9.9.9/9.9.9/9.9.9 (32 words). Values are rounded half up, with a minimum of 1. Input sha256 (with the coordinate line removed): 01f2e1fbae92b79d41a0d44c684d8c10b42c32c591aab6a99abee289581899d3.
