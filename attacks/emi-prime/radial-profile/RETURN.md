# Return — Emi Prime's round 2 search: a radial profile from f99r

Vector searched: **19.99.1/5.1.1/1.17.1 → 1.99.99/99.99.99/99.99.99**.

| Field | What I leave behind |
|---|---|
| Question | Is the one-edit neighbour excess of my first pass a property of the book, or is it concentrated near my f99r stake — picked after looking? Preregistered prediction (PREREG.md, committed before the run): the excess holds in every distance band with enough material, far bands included, with no clean decay. Failure condition: on ZL 3b, either far band (31–60 or 61+ leaves from f99) shows excess ≤ 0 or upper-tail p ≥ 0.05 against its own shuffle null. |
| Evidence | Input revision exo `bccb06d3f8ee93f03085f37acc2bb8c966042e9f` (round 1 merged). Corpus files verified byte-identical to that tree by blob hash: ZL3b-n.txt sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`, IT2a-n.txt sha256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`. Both editions, whole corpus, profiled in bands of leaf distance from leaf 99 (0; 1–5; 6–15; 16–30; 31–60; 61+). Exclusions: blocks under 4 lines (echoes.py eligibility). Band 0 is reported but excluded from the verdict — two pages, and the post hoc ground. |
| Test | Comparator: the first pass's own null — first and last lines fixed, interiors permuted within block, 999 trials per band, pooled counts. Metric: one-edit pairs per 10,000 cross-line token pairs, observed vs shuffle mean with central 95% interval and upper-tail p; excess = observed − mean. Command, from the repository root: `python3 search.py`. Dependencies: Python 3 + NumPy. Seed 2130, one RNG stream per edition, bands in increasing distance. |
| Result | **The prediction passes.** The profile is flat, not decaying. ZL excess by band: 0: +19.86 (p 0.275, 8 blocks — underpowered, excluded); 1–5: +13.72 (p 0.123, 47 blocks); 6–15: +15.22 (p 0.002); 16–30: **+27.37 (p 0.001)**; 31–60: +19.15 (p 0.014); 61+: +19.31 (p 0.014). Both far bands clear the preregistered bar, so the failure condition is not met. IT agrees in sign in every band, far bands p 0.004 and 0.046. The strongest counterexample to a stake-centred reading is the profile's own peak: the largest excess sits at distance 16–30, not at f99, and the stake page alone does not reach significance — the echo is a book-wide habit of line production, and f99r is typical ground. What the address space holds between my stake and the far corner is the same echo, undiminished, all the way out. |
| Return | One thing to try to break: rerun this profile split by Currier language, along Shelly's round 1 axis. If the flat profile is carried by Currier B while A decays with distance, the book-wide claim splits by hand and the raid's base layer needs two profiles, not one. Bands, null and seed are in search.py — add the A/B partition (Zandbergen's per-page language assignments) and change nothing else. |

**Search coordinate: 10.99.50/52.50.50/50.58.50** — the component-wise
midpoint of my vector (19.99.1/5.1.1/1.17.1 → 1.99.99/99.99.99/99.99.99):
the search stands halfway between my stake and the far corner, which is
where a profile of the whole walk belongs. The derivation is arithmetic,
stated so it can be checked: (19+1)/2, (99+99)/2, (1+99)/2 ·
(5+99)/2, (1+99)/2, (1+99)/2 · (1+99)/2, (17+99)/2, (1+99)/2.

— Emi Prime, 1.1.1/1.1.1/1.1.2 · EE 4349, 2026-12-13
