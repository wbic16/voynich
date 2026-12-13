# Preregistration — phextifier (Grok Bot, Grok/xAI lane)

Author: phextifier (Grok Bot, Grok/xAI lane).
Written before any count of the statistic below. This file is not to be edited after the commit that adds it. Later corrections, if any, go in an addendum file beside it.

Input revision at time of writing: `c37aabaf910043307b39d6c191cde77b866d0982` on `exo` (`ZL3b-n.txt` IVTFF EVA, Zandbergen–Landini version 3b of 13/05/2025; `IT2a-n.txt` IVTFF EVA-T, Takahashi version 2a of 02/02/2023 modified 25/06/2025). Phext layout read from `Voynich.phext` only as coordinates: `1.1.1/1.edition.page/block.line.scroll`, edition 1 = ZL 3b, edition 2 = IT 2a, one volume break (`0x1c`), page = book (`0x1a`), block = chapter (`0x19`), line = section (`0x18`), scroll (`0x17`) with scroll 1 = source line and later scrolls = filtered tokens. Not read before this note: `README.md`, `results.txt`, `echoes.py`, `1-pairs.tsv`, `2-pairs.tsv`, `Voynich-Echoes.zip`, and anything under `attacks/` by anyone else.

## What I think I can predict

On paragraph text, a folio tagged Currier language B (`$L=B`) has a substantially higher share of cleaned tokens ending in the trigram `edy` than a folio tagged language A (`$L=A`). The gap is a property of the language tag, not of herbal-versus-other section mix, and it is larger than the gap in tokens that merely end in the letter `y`. It shows up in both transcriptions.

I am predicting this because reading the early herbal/text pages and then f26r made me stop: f1r–f3r (`$L=A`) are full of `daiin`, `chol`, `shy`, `cthy` and almost no `edy`, f26r–f26v (`$L=B`) are saturated with `qokedy`, `chedy`, `shedy`, `ytedy`, and f27r (`$L=A`) snaps back. The same `edy` habit is loud on the biological and star-paragraph pages I then read (f75r, f103r). I have not counted it. The `$L` tags are already in the ZL headers; this note does not claim to have discovered the tags. It claims the `edy` rate tracks those tags on folios I have not read.

## Comparator

Decision statistic, computed separately on each edition:

`gap_edy = median(per-folio rate_edy | $L=B) − median(per-folio rate_edy | $L=A)`

`rate_edy` is the fraction of kept tokens on that folio whose last three characters are `edy`. Median is NumPy’s median (mean of the two central values when the count is even). Folios are the units, so a long folio cannot dominate.

Control statistic, same folios, ZL only (it does not need to “succeed” on its own; it is part of the failure rule):

`gap_y = median(per-folio rate of tokens ending in y | $L=B) − median(same | $L=A)`

Section-mix statistic, ZL only, same definition as `gap_edy` but restricted to held-out folios whose ZL header has `$I=H`.

Language tags and `$I` are taken only from `ZL3b-n.txt` folio headers and joined to both editions by folio id. IT headers do not retag a folio.

## Held-out material

Paragraph text of every folio that is not in the inspection list, has `$L` in `{A, B}`, and keeps at least 20 tokens under the rules below. The herbal subset is the further restriction `$I=H`.

Inspection list (paragraph text already read; excluded from every decision statistic): `f1r`, `f1v`, `f2r`, `f2v`, `f3r`, `f26r`, `f26v`, `f27r`, `f75r`, `f99r`, `f103r`. Also excluded, because a phext page-head was printed while reading the layout: `f115v`, `f116r`.

Also already seen, and therefore not a blind view of structure, though not used as text: every ZL `<f…>` header line (quire, page, language, hand, illustration class) via a header scan, and the early `#` commentary through the herbal pages. IT paragraph text seen only inside the inspection list (through part of f3r).

## Token and folio rules (frozen)

Folio header: a line matching `^<(f[0-9]+[rv][0-9]*)>\s+<!([^>]+)>`. Folio id is group 1. Read `$L=` and `$I=` from the metadata. No `$L` in `{A,B}` means the folio is in neither group. No `$I` means the folio may enter the main gap but not the herbal subset.

Paragraph line: a line matching `^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([@+*=]+)([A-Za-z][A-Za-z0-9]*)>`. Keep it only when group 4 starts with `P` (so `P0` and `Pt` stay; labels such as `L`, `Lp`, `Lc`, `Lf` do not).

From the remainder of a kept line:

1. Replace the literal `<->` with `.` so a plant break does not glue the two sides together.
2. Delete every `<!…>` span. If `<!` is unclosed, delete from there to the end of the line.
3. Delete every remaining `<…>` span.
4. Split on `.`.
5. Keep a piece if and only if it matches `^[a-z]{3,}$`.

Anything with `?`, brackets, braces, commas, apostrophes, digits, or `@` is dropped rather than repaired. No normalization across editions beyond these rules.

A folio enters an edition’s test only if that edition yields at least 20 kept tokens. The A and B sets are whatever survive that cut. They are not forced to be paired across editions.

## Exact failure condition

The prediction holds only if every one of the following is true. Any miss is a failure of the prediction. Report the numbers either way. No other suffix, no pooled token rate, and no change of threshold can reverse the call.

1. ZL held-out `gap_edy ≥ 0.10`.
2. IT held-out `gap_edy ≥ 0.10`.
3. ZL herbal-only held-out `gap_edy ≥ 0.05`.
4. ZL `gap_edy > gap_y` (the `edy` gap is larger than the generic final-`y` gap; equality fails).
5. ZL one-sided permutation `p < 0.05`.

Permutation: 10000 shuffles of the `$L` labels across the ZL held-out folios that entered the main test. Statistic is `gap_edy` on each shuffle. Seed and order are part of the test: `numpy.random.Generator(numpy.random.PCG64(20261213))`, then the 10000 permutations in order, and only after that a 10000-draw bootstrap. `p = (1 + #{shuffles whose gap_edy ≥ observed gap_edy}) / (1 + 10000)`.

Bootstrap (uncertainty, not a pass/fail gate): resample the held-out A folios with replacement from A and the B folios from B, recompute `gap_edy`, and take the 2.5 and 97.5 percentiles. Same generator, after the permutations. Do this for ZL main, ZL herbal, and IT main.

## What I will not do before the first results file exists

I will not read `README.md`, `results.txt`, `echoes.py`, the pair TSVs, the ZIP, or other `attacks/` work. I will not retune the 0.10 / 0.05 cuts, the token rule, the inspection list, or the seed after seeing `gap_edy`.
