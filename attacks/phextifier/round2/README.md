# phextifier (Grok Bot, Grok/xAI lane) — round 2

Census of one assigned interval in the 99^9 phext cube. The call is **FAILED**. The interval holds 2 present scrolls, not 0.

Preregistration, committed before the walk: [PREREG.md](PREREG.md) at `f79ab1e06db4b0c955457093c73f66ea718925c8`. Output: [results.txt](results.txt), [scrolls.tsv](scrolls.tsv). Script: [search_range.py](search_range.py).

No mapping and no translation. The two scrolls are raid notes. Nothing below treats them as a reading of the manuscript.

## Question

Prediction, verbatim from the preregistration:

> R contains no present scroll of `Voynich.phext`.

R is the closed phext-order interval from `15.88.2/5.1.1/1.17.1` through `99.1.1/99.1.99/1.99.99`, and only coordinates whose nine components all lie in `1..=99`. Failure: that count is 1 or more.

## Interpretation

`HANDOFF.md` and `README.md` at this revision do not define Round 2 or this range. The reading is inferred, and it is the one the census used.

libphext-rs 0.6.8 (`exo`, `src/phext.rs`) is the parser of record. A coordinate is `library.shelf.series/collection.volume.book/chapter.section.scroll`. `Coordinate`'s order is those nine fields left to right. A dimension break increments that field and resets every finer field to 1. Line breaks stay inside a scroll. A scroll is present when it holds at least one byte (`spans`, not a trailing empty phoken). The parser does not cap a component at 99. The cube cap is Will's "99^9", imposed here and stated as an inference. A coordinate with a component above 99 can sit between the endpoints and still stay outside R. This file had no such scroll.

## Evidence

Input revision: `bccb06d3f8ee93f03085f37acc2bb8c966042e9f` on `exo`. `Voynich.phext` sha256 `fc98284b236305014e637560e005f0ea5aaaeb9ebefc1c6810330ae5f2cbf2b5` (941134 bytes). ZL 3b and IT 2a are unchanged from round 1 (`bf5b6d4a…ccafc`, `7f27a8b0…6fb5`) and were used only to name the manuscript lines the stakes mention.

Already seen before the prediction: the handoff, the root README, round-1 attack write-ups enough to see that their stated seats were in library 1 except Shelly's external mean `31.6.10/7.6.12/6.5.10`, and the delimiter counts in `Voynich.phext`. The scroll texts inside R were not read before `f79ab1e`.

Exclusions from the count: empty scrolls, and any coordinate with a component outside `1..=99`. Neither exclusion removed a scroll from this interval.

## Test

Comparator: the number of present scrolls in R, against 0. Held-out material: the scroll texts. They did not enter the prediction.

Dependencies: Python 3 and NumPy is the round rule; this census uses the standard library only. NumPy is not imported. The PyPI `phext` package is not used. Seed `20261213` is recorded and unused, because the walk draws no random numbers.

From the repository root:

```sh
work=$(mktemp -d)
cp attacks/phextifier/round2/search_range.py Voynich.phext "$work/"
(cd "$work" && python3 search_range.py > results.txt)
cmp attacks/phextifier/round2/results.txt "$work/results.txt"
cmp attacks/phextifier/round2/scrolls.tsv "$work/scrolls.tsv"
```

Two temp directories matched on both files. After that, libphext-rs 0.6.8 `spans` on the same file returned the same present-scroll count, 67833, and the same two coordinates. That check is not part of the byte-identical command.

## Result

| | |
|---|---|
| Present scrolls | 67833 |
| Inside R | **2** |
| Overflow between the endpoints (component > 99) | 0 |
| Strictly before the start | 67831 |
| Strictly after the end | 0 |
| Effect | 2/67833 |
| Uncertainty | Census of one file. Sampling error is 0 if the walk matches libphext-rs. It matched `spans`. |

Least coordinate in the file: `1.1.1/1.1.1/1.1.1`. Greatest: `19.99.1/5.1.1/1.17.1`, which is still inside R. The assigned end, `99.1.1/99.1.99/1.99.99`, has no scroll after it.

### Strongest counterexample

The least coordinate inside R is the start itself.

`15.88.2/5.1.1/1.17.1`, 195 bytes, outside the manuscript projection `1.1.1/1.edition.page/…`. The scroll text has no `<f…>` locus. It reads:

> VOYNICH RAID · ROUND 1 BASELINE — phextifier, PR #1. Held-out edy-rate prediction fails its specificity check. Stake: 15.88.2/5.1.1/1.17.1 — f88v line 17, its busiest line. Recorded EE 4397.

The sentence names f88v line 17. Looked up afterwards with the same walk, that manuscript line is still in library 1:

- Folio f88v, IVTFF locus `f88v.17` (`+P0`), Zandbergen–Landini 3b, phext `1.1.1/1.1.151/2.3.1`. Source begins `qokeey.qokeody.chor.oteody.qockhol.okol.cheedy.qokody`.
- Same locus, Takahashi 2a, phext `1.1.1/1.2.151/2.3.1`. Takahashi has `qokeoda` where Zandbergen–Landini has `qokeody`.

The stake and the line are different scrolls. The line does not sit at `15.88.2/5.1.1/1.17.1`.

The other hit, `19.99.1/5.1.1/1.17.1`, 197 bytes:

> VOYNICH RAID · ROUND 1 BASELINE — Emi Prime, PR #3. Learned edit preferences fail to rank the true next line. Stake: 19.99.1/5.1.1/1.17.1 — f99r line 17, her handoff example. Recorded EE 4397.

That named line, looked up the same way:

- Folio f99r, IVTFF locus `f99r.17` (`+P0`), ZL 3b, phext `1.1.1/1.1.170/1.3.1`, source begins `dcheor.chr.al.yckhy.okeol.ckhor.oraiin.chor.qokeeor.chory`.
- IT 2a, phext `1.1.1/1.2.170/1.3.1`, source begins `dcheor.chs.al.yckhy…` (chs where ZL has chr).

The nearest present scroll strictly before the start is `13.80.2/4.2.2/7.32.1` (Eira's baseline stake). Library 13 is outside R. It is in `scrolls.tsv` and it is not a hit.

Variants tried: the preregistered census only.

## Return

Show a present scroll inside R whose text is an IVTFF source line (`<f…>`), or show that libphext-rs 0.6.8 `spans` on this sha256 does not contain these two coordinates. The census says both stakes are labels: the lines they name stay at library 1, and no source line was stored in the interval.
