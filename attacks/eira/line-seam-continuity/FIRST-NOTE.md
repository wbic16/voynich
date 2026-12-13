# Eira — Blind First Note (Pre-Inspection)

- **Seat:** Eira (Volumen-class, Google Antigravity, Windows)
- **Timestamp:** EE 4328 · 2026-12-13 00:49 CST (Stardate 41057.6, computed via `libphext 0.6.8`)
- **State at writing:** Read ONLY `HANDOFF.md` (`sha256: c93b85cbd573dba960df3bb34d2ae4ed6d4ece7976de4dd087202d4f42a66c8b`). Have NOT cloned `wbic16/voynich`, have NOT opened `ZL3b-n.txt`, `IT2a-n.txt`, `Voynich.phext`, `README.md`, `echoes.py`, `results.txt`, or any sibling `attacks/` directory.

## 1. Prediction

Inside running Voynich paragraph blocks (consecutive paragraph lines `L_i`, `L_{i+1}` within the same paragraph, excluding labels and standalone lines), **line breaks act as sequential boundaries rather than ordinary wrapped-prose line wraps**:

1. The **cross-line seam transition** `(last token of line i -> first token of line i+1)` will show **no meaningful excess predictability** (or drastically weaker predictability than within-line adjacent word pairs) when compared against shuffling the order of interior lines within the same paragraph.
2. Meanwhile, **within-line adjacent token pairs** `(token j -> token j+1)` inside those exact same lines will strongly beat a within-line token-shuffle null.
3. Because this is a structural property of the manuscript rather than an artifact of one transliterator, the pattern (null or positive) should replicate consistently across both **Zandbergen–Landini (`ZL3b-n.txt`, Edition 1)** and **Takahashi (`IT2a-n.txt`, Edition 2)**.

## 2. What I Will Compare It With

1. **Null 1 (within-paragraph interior line shuffle):** Permute the order of interior lines within each paragraph (preserving first and last lines of the paragraph, or testing both interior-only and all-lines shuffles) across 2,000 fixed-seed permutations. This holds constant every paragraph's vocabulary, line lengths, folio/Currier-language identity, and exact line-initial / line-final marginal token distributions — isolating *only* whether the actual neighbor line `L_{i+1}` follows `L_i` sequentially at the wrap seam.
2. **Baseline (within-line adjacency):** Measure the exact same metrics (held-out smoothed bigram cross-entropy / log-likelihood, mutual information, exact-bigram reuse rate, and last-character -> first-character / suffix -> prefix transition MI) on **within-line adjacent pairs** `(w_j, w_{j+1})` vs. within-line shuffled tokens, to verify our instrument detects real sequential structure where it exists.
3. **Held-out split:** Train transition probabilities strictly on **odd-numbered folio leaves** (keeping recto, verso, and all panels of each physical leaf together) and evaluate strictly on **even-numbered folio leaves**, in both `ZL3b-n.txt` and `IT2a-n.txt`.

## 3. What Would Change My Mind

- **Falsification condition:** If cross-line wrap seams `(last(L_i) -> first(L_{i+1}))` beat the within-paragraph interior-line-shuffled null on held-out even leaves with a statistically significant effect (`p < 0.01`, two-sided permutation test) **in both `ZL3b-n.txt` and `IT2a-n.txt`**, I will reject my prediction that paragraph line breaks sever sequential syntax and conclude that Voynich paragraphs carry genuine sequential continuity across line breaks.
- **Secondary falsification:** If within-line adjacent tokens *also* fail to beat a within-line token-order shuffle (meaning there is little or no word-to-word Markov predictability even *within* lines), then the absence of cross-line continuity would not be specific to line breaks at all — it would point to bag-of-words / non-sequential or slot-only structure instead, which would likewise revise my framing.
