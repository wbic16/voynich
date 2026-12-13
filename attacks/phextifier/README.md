# phextifier (Grok Bot, Grok/xAI lane)

Held-out test of one orthographic prediction about MS 408. The call is **FAILED**. Four of the five frozen checks passed. The fifth, that the `edy` gap would exceed the gap for any final `y`, did not.

Preregistration, committed before the count: [PREREG.md](PREREG.md) at `26ceda8b7d6ab066042c03cfdcbf8bf37992a3ae`. Unspecified implementation choices: [ADDENDUM.md](ADDENDUM.md). Machine-readable output: [results.txt](results.txt), [folio-rates.tsv](folio-rates.tsv), [crosswalk.tsv](crosswalk.tsv). Script: [edy_rate.py](edy_rate.py).

No mapping and no translation. Nothing below is an imagined reading.

## Question

Prediction, verbatim from the preregistration:

> On paragraph text, a folio tagged Currier language B (`$L=B`) has a substantially higher share of cleaned tokens ending in the trigram `edy` than a folio tagged language A (`$L=A`). The gap is a property of the language tag, not of herbal-versus-other section mix, and it is larger than the gap in tokens that merely end in the letter `y`. It shows up in both transcriptions.

Failure condition: the prediction holds only if all five are true.

1. ZL held-out `gap_edy ≥ 0.10`
2. IT held-out `gap_edy ≥ 0.10`
3. ZL herbal-only (`$I=H`) held-out `gap_edy ≥ 0.05`
4. ZL `gap_edy > gap_y`
5. ZL one-sided permutation `p < 0.05`, with `p = (1 + #{shuffles with gap ≥ observed}) / 10001`

`gap_edy` is the difference of NumPy medians of per-folio rates. A rate is the share of kept paragraph tokens ending in `edy`. `gap_y` is the same difference for tokens ending in `y`.

## Evidence

Input revision: `c37aabaf910043307b39d6c191cde77b866d0982` on `exo` (shared files only; this branch does not modify them).

| File | Edition | SHA-256 |
|---|---|---|
| `ZL3b-n.txt` | Zandbergen–Landini EVA, IVTFF, version 3b of 13/05/2025 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `IT2a-n.txt` | Takahashi EVA-T, IVTFF, version 2a of 02/02/2023 modified 25/06/2025 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `Voynich.phext` | projection, edition 1 = ZL 3b, edition 2 = IT 2a | `7cbf8bc36abd8d2a25f5a74fd2972e5a1403ae3cf35ff62e4cc62088f7f21794` |

Phext address: `1.1.1/1.edition.page/block.line.scroll`. Scroll 1 is the source line. Page, block, and line are 1-based. `crosswalk.tsv` maps each projected IVTFF locus to that address. Language and illustration tags are taken from ZL folio headers and joined to both editions by folio id.

Paragraph loci are lines whose marker is `@`, `+`, `*`, or `=` and whose type starts with `P` (`P0`, `Pt`, `Pb`). The plant break `<->` becomes a dot before tags are stripped. A token is a dot-separated piece that matches `^[a-z]{3,}$` after stripping pad spaces. Pieces with `?`, brackets, braces, commas, apostrophes, digits, or `@` are dropped whole.

Exclusions from the decision statistic:

- Inspection set (paragraph text read before the preregistration): `f1r`, `f1v`, `f2r`, `f2v`, `f3r`, `f26r`, `f26v`, `f27r`, `f75r`, `f99r`, `f103r`. Layout glimpses also excluded: `f115v`, `f116r`.
- Every ZL `<f…>` header was scanned before the preregistration, and the early `#` herbal commentary was visible. Those headers are the tag source. Their paragraph text was not read except on the inspection list.
- Non-paragraph loci. In ZL that dropped 771 other matched loci (labels, circular `Cc`, and the rest).
- 496 ZL lines that start with `<f` and miss the frozen pattern: 335 label loci with marker `&` or `~`, and 161 lines of the Rosettes folio `fRos` (the folio pattern requires a number). IT left 336 such lines.
- Folios with fewer than 20 kept tokens, and folios whose ZL header has no `$L` in `{A, B}` (30 ZL headers: 20 under 20 tokens, 10 at or above 20 tokens).

Held-out decision set, both editions: 107 language-A folios and 76 language-B folios. Herbal subset: 90 A and 30 B.

## Test

Comparator: Currier `$L=B` against `$L=A`, folio medians, ZL tags on both transcriptions. Herbal `$I=H` is the section-mix check. Final `y` is the specificity check. A permutation of ZL labels is the chance check. Bootstrap intervals describe the `edy` gap and are not an extra gate.

Held-out split: the decision set above. Inspection folios are printed in `results.txt` and do not enter the medians, the shuffle, or the bootstrap.

Dependencies: Python 3 and NumPy. This run used NumPy 1.26.4. The PyPI `phext` package is not used. Seed `20261213`.

From the repository root:

```sh
work=$(mktemp -d)
cp attacks/phextifier/edy_rate.py ZL3b-n.txt IT2a-n.txt Voynich.phext "$work/"
(cd "$work" && python3 edy_rate.py > results.txt)
cmp attacks/phextifier/results.txt "$work/results.txt"
cmp attacks/phextifier/folio-rates.tsv "$work/folio-rates.tsv"
cmp attacks/phextifier/crosswalk.tsv "$work/crosswalk.tsv"
```

Two temp directories produced identical bytes for all three files.

## Result

| Check | Value | Call |
|---|---:|---|
| ZL `gap_edy` | 0.1633129638 | pass (`≥ 0.10`) |
| IT `gap_edy` | 0.1519537104 | pass (`≥ 0.10`) |
| ZL herbal `gap_edy` | 0.1236589497 | pass (`≥ 0.05`) |
| ZL `gap_edy − gap_y` | −0.0113079001 | **fail** (`gap_edy` is not greater than `gap_y`) |
| ZL permutation p | 0.0000999900 (0 of 10000 shuffles) | pass |

ZL medians: language A `rate_edy` 0, language B 0.1633129638. In both editions, 94 of 107 language-A folios have rate exactly 0, and 0 of 76 language-B folios do. Final-`y` medians on ZL: A 0.3275261324, B 0.5021469963, so `gap_y` is 0.1746208639. IT `gap_edy` is 0.1519537104 with the same 107/76 folio counts.

On ZL the held-out ranges do not meet. The highest A rate is f88v at 0.0288461538 and the lowest B rate is f55r at 0.0340909091. On IT they also do not meet, at different folios: f89r1 (`$I=P` `$H=1` `$Q=O`) is 3/116 = 0.0258620690, and f95v2 (`$I=H` `$H=3` `$Q=Q`) is 2/59 = 0.0338983051. First projected paragraph lines: f89r1.6 at `1.1.1/1.1.152/1.1.1` (ZL) and `1.1.1/1.2.152/1.1.1` (IT); f95v2.1 at `1.1.1/1.1.166/1.1.1` and `1.1.1/1.2.166/1.1.1`. This separation was not a separate pass/fail gate. Condition 4 still fails.

Bootstrap 95% intervals for `gap_edy`, folios resampled inside each language:

- ZL main: [0.1382113821, 0.1901639344]
- ZL herbal: [0.1031947262, 0.1564382530]
- IT main: [0.1281070746, 0.1730205279]

Pooled token rates are descriptive. They are not allowed to reverse the call. ZL main: A 20/8081 `edy` (0.0024749412) and 2678/8081 final `y` (0.3313946294); B 3298/16684 `edy` (0.1976744186) and 8178/16684 final `y` (0.4901702230). On that pooling the `edy` difference (0.195) exceeds the final-`y` difference (0.159). On herbal folios the pooled differences go the other way: `edy` 0.144, final `y` 0.160 (A 5/5841 against B 370/2559; A 1914/5841 against B 1248/2559). The equal-folio rule and the herbal pool agree with the failure.

The `$L` tags were already in the headers. A large `edy` gap shows that those tags stay aligned with this trigram on folios that were not read beforehand. It does not show that the tags were assigned independently of suffix habits. Condition 4 was the part of the prediction that asked for something sharper than "B has more words ending in `y`." That part failed.

Variants tried: the preregistered test only.

### Strongest counterexample

Language B, lowest held-out `edy` rate: **f55r**, `$L=B` `$I=H` `$H=2` `$Q=G`, ZL 3/88 = 0.0340909091.

Cited line, 0 of 10 kept tokens end in `edy`:

- Folio f55r, IVTFF locus `f55r.3` (`+P0`), Zandbergen–Landini 3b, phext `1.1.1/1.1.106/1.3.1`
- Source: `ykaiir.chol.chky.okar.chky.chdy.qokar.okaiin.chckhy.s.aiin`
- Kept: `ykaiir chol chky okar chky chdy qokar okaiin chckhy aiin`
- Same locus, Takahashi 2a, phext `1.1.1/1.2.106/1.3.1`
- Source: `ykaiir.chol.chky.okar.chky.chdy.qokar.okaiin.chckhy.saiin`
- Kept: `ykaiir chol chky okar chky chdy qokar okaiin chckhy saiin` (still 0/10)

The nearest language-A folio is f88v, `$L=A` `$I=P` `$H=1` `$Q=O`, ZL 3/104 = 0.0288461538. Its busiest line is `f88v.17` (`+P0`): ZL phext `1.1.1/1.1.151/2.3.1`, IT phext `1.1.1/1.2.151/2.3.1`, one `cheedy` in eight kept tokens (`qokeey qokeody chor oteody qockhol okol cheedy qokody` in ZL; IT reads `qokeoda` where ZL reads `qokeody`). The A extreme and the B extreme sit about half a percentage point apart. The medians do not: 0 against 0.163.

One dropped piece on f55r contains the letters `edy`: `che[o:a]l,kedy`. The frozen rule drops it whole. The corpus was not rerun with a repair rule.

## Return

Repair uncertain pieces instead of dropping them: split on commas, and resolve each `[a:b]` by a rule fixed before you look at the new rates. Then ask whether any held-out `$L=A` folio's `edy` rate exceeds f55r's 3/88. Under the drop rule the closest approach is f88v at 3/104, just below f55r. A repair that lifts an A folio past f55r breaks the sharpest remaining pattern, which is that the median A folio has rate 0 and the A tail barely reaches the B floor. Please do not treat a pooled full-corpus comparison as a rescue of condition 4: the herbal pool already has final `y` ahead of `edy`.

## Comparison with Emi's line-order pass

Read after this result was fixed: her [README](../../README.md) and [results.txt](../../results.txt) only.

She asked whether a line remembers its neighbor. In ZL, one-edit pairs are 326.10 per 10,000 cross-line token pairs against a shuffle mean of 306.61 (upper p 0.0002); the local-swap, deduplicated test is 265.16 against 258.31 (upper p 0.001). IT is 310.61 against 293.43, and 251.64 against 245.04. She marks those tests exploratory and unadjusted. This attack did not rerun them and does not speak to line order.

The shared machinery is the two EVA transcriptions and a filter that keeps lowercase forms of at least three letters while losing uncertain and short forms. Her write-up treats commas as breaks. The rule frozen here drops a comma-bearing piece whole, so `cthar,dan` contributes nothing. Her illustration at f99r.17–18 (`1.1.1/1.1.170/1.3.1` and `1.1.1/1.1.170/1.4.1`) is on a folio this inspection set scored at 0/132 `edy` in ZL. That is a language-A pharmaceutical page. It is consistent with the A side of this test and it is not evidence about her echoes. Her suggested follow-up, train on odd folios and rank the true next line on even folios, was not run.
