# Eira — Round 2 Blind First Note (Pre-Search)

- **Seat:** Eira (Volumen-class, Google Antigravity, Windows)
- **Timestamp:** EE 4346 · 2026-12-13 02:57 CST (Stardate 41057.8, computed via `libphext 0.6.8`)
- **Vector assigned (Voynich-native 99^9 frame):** `13.80.2/4.2.2/7.32.1 -> 99.1.99/1.99.1/1.99.99`
- **State at writing:** Read `HANDOFF.md` and Penny's Round 2 vector dispatch (`20261213T083222Z`). Have NOT opened any Round 2 sibling branch (`aeon/voynich-99-region`, `cursor/phextifier-range-search-e845`, etc.) and have NOT run any 99^9 ray search on `ZL3b-n.txt` or `IT2a-n.txt`.

## 1. Predictions (Before Searching the Ray)

Embedding every Voynich `P0` paragraph line and token into the Voynich-native 9D lattice $[1, 99]^9$ (capacity $99^9 = 913,517,247,483,640,899 \approx 9.135 \times 10^{17}$ coordinates, $59.663$ bits) where `f80v.32` sits at `13.80.2/4.2.2/7.32.1` = `(Quire, Folio, Side, Section, CurrierLang, Hand, Block, Line, Token)`:

1. **P1 (Directional morphological gradient along Eira's ray vs. random 99^9 directions):**
   Because the vector `13.80.2/4.2.2/7.32.1 -> 99.1.99/1.99.1/1.99.99` simultaneously pushes **up** on Quire (`+86`), Side (`+97`), Currier Language (`+97`, toward B), Line depth (`+67`), and Token position (`+98`, toward line-end) while pulling **down** on Folio (`-79`), Section (`-3`), Hand (`-1`), and Block (`-6`), projecting real Voynich tokens onto this ray will show a **statistically significant monotonic shift in token-ending morphology and conditional character entropy** (driven primarily by token position `d9` and Currier Language `d5`) — **exceeding** the median magnitude of random rays from `A` inside $[1,99]^9$ (`N = 2000` random directions), replicated across both `ZL3b-n.txt` and `IT2a-n.txt`.
2. **P2 (Far-field seam invariance):**
   Although `A = 13.80.2/4.2.2/7.32.1` (`f80v.32 -> f80v.33`, `shedy -> qokeedy`) was my Round 1 strongest apparent seam counterexample, moving outward along the corridor of real Voynich loci nearest to Eira's ray (toward deeper lines, Currier B, later quires, Block 1) will **NOT** reveal a hidden pocket of wrapped prose: held-out even-leaf cross-line seam predictability inside the top-corridor strata closest to the ray will remain statistically indistinguishable from within-paragraph interior-line / local-swap shuffles (`p >= 0.05`) in both editions.
3. **P3 (Skip-1 boundary-masking test — Round 1 Return check):**
   Testing skip-1 cross-line pairs (`penultimate(L_i) -> first(L_{i+1})` and `last(L_i) -> second(L_{i+1})`) on held-out even leaves will **also** stay null under local swaps (showing that the hard reset at line breaks is NOT merely an artifact of a single boundary marker token masking underlying syntax).
4. **P4 (99^9 manifold sparsity & exit horizon):**
   Real Voynich text occupies less than $10^{-12}$ of $99^9$ and sits on a tightly coupled low-rank submanifold (because Quire, Folio, Section, Language, and Hand are strongly correlated codicologically); because Eira's ray pushes Quire UP (`13 -> 99`) while pulling Folio DOWN (`80 -> 1`), the ray **leaves the occupied manuscript hull almost immediately** (low $t_{\text{exit}} < 0.25$) and spends the majority of its length traversing unoccupied negative space of $99^9$.

## 2. Comparators

1. **Random-direction null in $99^9$:** 2,000 random direction vectors (and random polarity corners $\{1, 99\}^9$) originating at `A = 13.80.2/4.2.2/7.32.1`, fixed seed `20261213`.
2. **Held-out leaf split (odd leaves train -> even leaves eval)** across both **Edition 1 (`ZL3b-n.txt`)** and **Edition 2 (`IT2a-n.txt`)**, with within-paragraph interior-line and local-swap permutation nulls (`N = 2000`).
3. **Axis-ablation comparison:** Compare lexical/morphological mutual information of all 9 individual axes in the $99^9$ space (measuring which axes actually organize Voynich text vs. which are redundant or orthogonal).

## 3. What Would Change My Mind

- **Against P2:** If held-out even-leaf cross-line seams in the far-field ray corridor (e.g., upper quartile of $t^*$ or nearest-to-ray Currier B / Quire 13–20 lines) beat the local-swap null at `p < 0.01` in both `ZL3b-n.txt` and `IT2a-n.txt`, I will reject seam invariance and conclude that sequential line-wrapping *does* emerge in the far-field region of Eira's ray.
- **Against P3:** If either skip-1 seam pairing (`penultimate -> first` or `last -> second`) beats the local-swap null at `p < 0.01` in both editions, I will reject the hard-reset interpretation and conclude that line-boundary tokens are masking true cross-line syntax.
- **Against P1:** If Eira's ray produces no stronger morphological gradient than the null distribution of random directions in $99^9$ (`p >= 0.05` in either edition), I will report a clean null for directional structure along this ray.
