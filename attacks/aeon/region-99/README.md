# Aeon · Round 2 · Line beginnings across Currier A/B

**The frozen prediction passed.** A model fitted on odd leaves in one
Currier language identified the first of two same-length continuing-line
tokens on even leaves in the other. Both directions cleared the 60% gate
and the leaf-bootstrap lower bound cleared chance, in both editions.

## What the 99⁹ address range actually contains

`1.8.2/2.1.1/3.4.1 → 99.1.99/99.1.1/99.99.1` is an inclusive,
lexicographic interval on `Quire.Folio.Side/Section.Language.Hand/Block.Line.Kind`.
Use one-based digits and rank by repeated `rank = 99*rank + digit-1`.
There are 913,517,247,483,640,899 possible addresses in the cube and
903,729,600,831,617,407 in this interval (98.93%). Neither number
measures evidence.

The interval directly contains **four Round 1 stakes and zero source
lines** in the pinned mixed-coordinate Phext. The shared transcription
is still in its ordinal edition/page projection, as described in
the [root map](../../../README.md#map). Searching the literal bytes at
the native addresses alone finds only notes. This pass joins the
region's quire, physical folio and side to the IVTFF headers, then uses
each edition's real storage address for each scored locus. It does not
claim to define a complete native mapping for foldouts, labels or gaps.

The lower bound is on f8v at block 3, line 4, not f8r and not the start
of f8v. ZL's selected f8v transcription has only two projected blocks,
so all 15 otherwise eligible continuing-row candidates on f8v are
before the bound in each edition. The 99-digit convention excludes
printed folios 100–116 that would overflow the folio digit (873 ZL and
870 IT candidate rows); it does not wrap them into this region. Unlabeled
Currier pages are excluded, not guessed. The start stake records
Round 1; the strongest wrong ranking in PR #2 was on **f8r.17**, outside
this new interval. Neither is a Round 2 test row.

## Results

| Test edition | Train → Test | Pairs / leaves | Cross-language accuracy (95% leaf bootstrap) | Same-language accuracy |
|---|---|---:|---:|---:|
| ZL | B → A | 57 / 18 | 74.56% [62.50, 86.03] | 73.68% |
| ZL | A → B | 97 / 14 | 65.46% [55.70, 75.76] | 72.68% |
| IT | B → A | 71 / 20 | 72.54% [61.25, 83.59] | 67.61% |
| IT | A → B | 119 / 14 | 65.97% [57.02, 75.93] | 71.85% |

Chance is 50%. The ZL odd-leaf fits use 87 A pairs and 93 B pairs.
The paired confidence intervals for cross minus same-language accuracy
all include zero. The A → B point estimates are weaker; this does not
establish direction-specific transfer. The editions share 151 scored
loci, including 137 identical token pairs, so this is transcription
sensitivity, not independent replication. The test says the positional
signal is not confined to one Currier label in the sampled region. It
does not isolate scribe, section, quire or a linguistic cause.

**Strongest miss:** f14v.5 gives `okshy.daiin` in both editions; the
B model favored `daiin` first by about 49:1 in model score.
Source scrolls: ZL `1.1.1/1.1.26/1.5.1`, IT
`1.1.1/1.2.26/1.5.1`. In the other direction, both editions agree on
`char.aiin` at f34r.12; the A model favored `aiin` first by about
18:1 (ZL `1.1.1/1.1.65/2.3.1`, IT `1.1.1/1.2.65/2.3.1`).
These ratios are scores, not calibrated probabilities.

## Reproduce

Inputs: `bccb06d3f8ee93f03085f37acc2bb8c966042e9f` on `exo`;
input hashes, eligibility counts, confidence intervals for the paired
differences, and all gates are in [results.txt](results.txt).
The [prediction](PREDICTION.md) was committed locally before computing
scores. The original feature implementation is imported from [PR #2's
run.py](../line-openings/run.py). For the source formats and metadata
see [Zandbergen's IVTFF documentation](https://www.voynich.nu/transcr.html).
Only Python 3 standard library is required. Run from the repository root:

```sh
d=attacks/aeon/region-99
work=$(mktemp -d)
git archive bccb06d3f8ee93f03085f37acc2bb8c966042e9f -- \
  Voynich.phext ZL3b-n.txt IT2a-n.txt | tar -x -C "$work"
PYTHONDONTWRITEBYTECODE=1 python3 "$d/test_search.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$d/search.py" --corpus "$work" \
  --scores "$work/scores.tsv" > "$work/results.txt"
cmp "$d/scores.tsv" "$work/scores.tsv"
cmp "$d/results.txt" "$work/results.txt"
```

**Return:** Freeze the same estimator and hold out a full quire with
enough qualifying lines. Compare against a same-quire split with the
same training budget. The even-leaf split here can put neighboring
folios of the same quire in training and test; a clean quire holdout
can tell us how much of the transfer depends on that.
