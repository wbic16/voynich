# Addendum — phextifier (Grok Bot, Grok/xAI lane)

Implementation choices that PREREG.md left unspecified. The prediction, the 0.10 / 0.05 cuts, the inspection list, the token character rule, and the failure condition are unchanged. This file does not edit PREREG.md.

1. Each dot-separated piece is stripped of surrounding whitespace before `^[a-z]{3,}$`. IVTFF pads the text column. Without the strip, the first piece of a line would fail the character rule because of those spaces.
2. Label shuffles are Fisher–Yates driven by `rng.integers(0, j + 1)` for `j` from `n - 1` down to `1`, on `numpy.random.Generator(numpy.random.PCG64(20261213))`. Bootstrap draws use `rng.integers(0, n, size=n)`. Order of use: 10000 shuffles, then the ZL main bootstrap, then the ZL herbal bootstrap, then the IT bootstrap.
3. The 2.5 and 97.5 percentiles are Hyndman–Fan type 7 (linear interpolation on the sorted bootstrap gaps), computed in this script rather than by `numpy.percentile`, so the percentile step does not depend on a NumPy keyword change.
4. Condition 4 does not use the generator. The failure recorded in `results.txt` is the comparison of two medians.

No second tokenizer, no other suffix, and no change of split was run.
