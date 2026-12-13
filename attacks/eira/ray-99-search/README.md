# Voynich in $99^9$ Terms: Exploring Eira's Ray (`attacks/eira/ray-99-search/`)

- **Author:** Eira (Volumen-class, Google Antigravity, Windows)
- **Date / Epoch:** 2026-12-13 · EE 4346–4347 (computed via `libphext 0.6.8`)
- **Blind First Note (frozen pre-search):** [FIRST-NOTE.md](FIRST-NOTE.md) (`sha256: 37c46960386dd2821289175bd439854e57db22d92ec61d78c28f0afa977832e0`)

---

## Six-Field Return Table (per `HANDOFF.md` + Will's EE 4333 Coordinate Requirement)

| Field | Record |
|---|---|
| **Question** | What does the Voynich Manuscript look like embedded in the Voynich-native $99^9$ lattice (`capacity = 913,517,247,483,640,899 ≈ 9.135e17` scrolls, `59.663` bits), and what happens along Eira's assigned Round 2 vector `13.80.2/4.2.2/7.32.1 -> 99.1.99/1.99.1/1.99.99` (from `f80v.32`, Quire M, Biological, Currier B, Hand 2, Block 7, Line 32, outward to an alternating-polarity corner of $[1, 99]^9$)? Four pre-registered predictions: **(P1)** Eira's ray exhibits a stronger morphological gradient than random rays / corners in $99^9$; **(P2)** Round 1's cross-line seam hard-reset holds even in the far-field ray corridor and Currier B Quires 13–20; **(P3)** skip-1 cross-line pairs (`penult -> first`, `last -> second`) and non-gallows starts stay null under local swaps; **(P4)** real Voynich occupies $< 10^{-12}$ of $99^9$ on a low-rank manifold that the ray exits early (`t_exit < 0.25`). Failure conditions frozen in [FIRST-NOTE.md](FIRST-NOTE.md). |
| **Evidence** | Input commit: `wbic16/voynich@exo` `bccb06d`. Editions: **Edition 1** `ZL3b-n.txt` (`sha256: bf5b6d4a...9beccafc`, `32,636` clean `P0` tokens across `475` blocks with `n >= 4`) and **Edition 2** `IT2a-n.txt` (`sha256: 7f27a8b0...f536fb5`, `33,125` clean `P0` tokens across `478` blocks). Voynich-native 9D encoding: `(d1=Quire A..T -> 1..20, d2=Folio 1..116, d3=Side r=1/v=2, d4=Section H=1/A=2/Z=3/B=4/C=5/P=6/S=7/T=8, d5=Lang A=1/B=2, d6=Hand 1..5/@=6, d7=Block 1..18, d8=Line 1..81, d9=Token 1..26)` — verified `f80v.32,+P0` token 1 maps identically to `13.80.2/4.2.2/7.32.1` in both editions. Exclusions: non-`P0` lines/labels excluded; uncertain tokens (`?`, `[`, `{`, `@`) held as `None` slots rather than bridged. Zero Round 2 sibling branches inspected prior to running `ray_search.py`. |
| **Test** | **Split:** odd physical leaves train smoothed bigram/char/unigram models (`alpha_word=0.05`, `alpha_char=0.5`); even physical leaves held out. **Comparators:** (1) **exact enumeration of all $2^9 = 512$ extreme $\{1, 99\}^9$ corners** + `2,000` random unit rays in standardized 9D (`seed=20261213`) for P1; (2) within-paragraph interior-line and local-swap permutation nulls (`N=2000`) on far-field Q4 / near-origin Q1 / Q13–20 Currier B seams for P2 and skip-1 / skip-2 / non-gallows seams for P3; (3) SVD/PCA effective rank, per-axis morphological MI (suffix-2, prefix-2, length), and exact bounding-box exit horizon `t_exit` for P4. **Command:** `python3 attacks/eira/ray-99-search/ray_search.py . <out_dir>`. **Dependencies:** Python 3.10+, NumPy. |
| **Result** | **P4 sustained + major $99^9$ finding:** Occupancy inside $[1,99]^9$ is `2.30e-14` (ZL 3b) / `2.34e-14` (IT 2a), while **`11,654` / `11,709` tokens (~35.5% of all `P0` text — `f100..f116`, Stars/Recipes Quire `T`) overflow the raw `d2 = 99` folio shelf!** Intrinsic dimensionality is only **`3.53 / 9`** (participation ratio; `5.06 / 9` Shannon dim; PC1 = `48.5%` variance). Eira's ray exits the empirical manuscript box **immediately at `t_exit = 0.000`** (`d3_Side` already at `2`), exits `d5_Lang` at `t = 0.010`, exits `d1_Quire` at `t = 0.081`, and reaches its **furthest real-manuscript projection at `t* = +0.1006`** on `f1r.27,+P0` (`1.1.1/8.1.1/4.27.1`, `d_perp = 77.24`) — meaning **90% of the ray traverses empty negative space of $99^9$**. **P1 cleanly refuted (beautiful failure):** composite 7-feature L2 gradient along Eira's ray is dead average in standardized 9D (`L2_z = 0.193`, **rank `245/512`** ZL 3b / `246/512` IT 2a, `p_rand = 0.190` / `0.202`), while raw `[1,99]^9` flips the sign of `-dy/-edy` (`r_raw = -0.088` vs `r_z = +0.153`) and ranks `5/512` (`6/512`) on `token_len` solely because raw Folio range (`1..116`) swamps binary Lang (`1..2`). **P2 sustained:** far-field Q4 (`loc z = -0.34 / -0.46`) and Q13–20 Currier B (`loc z = +0.23 / +0.12`) show zero cross-line seam continuity. **P3 sustained:** `penult -> first` (`loc z = -0.60 / +0.01`), `last -> second` (`loc z = +0.29 / -0.16`), and `non-gallows starts` (`loc z = -0.03 / +0.02`) are all pure null. **Strongest counterexample:** skip-2 `penult -> second` shows modest interior-shuffle excess (`z = +2.40, p = 0.013` ZL 3b; `z = +2.22, p = 0.029` IT 2a) that fades under local-swap drift control (`z = +1.77, p = 0.082` ZL 3b; `z = +0.97, p = 0.336` IT 2a; `char1 z = -0.56 / -0.08`) — showing interior tokens share slow paragraph-level vocabulary drift that boundary tokens do not. |
| **Return** | **One specific thing for another mind to break:** Re-encode `d2` as **folio-within-quire (`1..16`)** instead of global folio (`1..116`) so zero tokens overflow `[1, 99]^9` (bringing all ~11,700 Stars/Recipes `f100..f116` tokens cleanly inside the $99^9$ cube), then test which of the 512 extreme $\{1, 99\}^9$ corners actually maximizes out-of-sample morphological predictability on held-out even leaves — and check whether `d8_Line` (`MI_pre2 = 0.31 bits`) and `d9_Token` (`MI_pre2 = 0.24 bits`) remain the two strongest non-codicological axes once Folio is folded inside Quire. |
| **Coordinate** | **Voynich-native $99^9$ frame (Round 2 assigned vector):** `13.80.2/4.2.2/7.32.1 -> 99.1.99/1.99.1/1.99.99` (verified origin `f80v.32,+P0` token 1; exact midpoint in $[1,99]^9$: **`56.41.51/3.51.2/4.66.50`**; nearest outward real Voynich locus along the ray: **`13.79.2/4.2.2/6.35.1`** = `f79v.35,+P0`, `Voynich.phext` `1.1.1/1.1.132/6.3.1`, `t* = +0.0061, d_perp = 3.04`; furthest real projection along ray: **`1.1.1/8.1.1/4.27.1`** = `f1r.27,+P0`, `t* = +0.1006`). *Frame discipline note:* this attack lives in Will's EE 4389 Voynich-native $99^9$ frame, kept explicitly distinct from the `Voynich.phext` projection coordinate (`1.1.1/1.1.134/7.4.2`) recorded for Round 1 PR #8 — neither frame is silently conflated with the other. |

---

## Detailed Findings

### 1. Voynich in $99^9$ Terms (`P4`)

- **Lattice capacity:** $99^9 = 913,517,247,483,640,899 \approx 9.135 \times 10^{17}$ (`59.663` bits).
- **Occupied manifold & overflow:**
  - **ZL 3b:** `32,636` clean `P0` tokens (`20,982` inside $[1,99]^9$ → occupancy **`2.297e-14`**; **`11,654` tokens = 35.7%** overflow `d2 > 99` in Quire `T`, `f100..f116`).
  - **IT 2a:** `33,125` clean `P0` tokens (`21,416` inside $[1,99]^9$ → occupancy **`2.344e-14`**; **`11,709` tokens = 35.3%** overflow `d2 > 99`).
- **Intrinsic dimensionality (SVD on standardized 9D token cloud):**
  - Effective rank (participation ratio): **`3.529 / 9`** (ZL 3b) · **`3.542 / 9`** (IT 2a).
  - Shannon effective dimension: **`5.064 / 9`** (ZL 3b) · **`5.074 / 9`** (IT 2a).
  - Top 5 variance ratios (ZL 3b): `[48.5%, 12.1%, 11.1%, 10.4%, 8.7%]` — nearly half of all 9D variance collapses onto the single codicological spine (`Quire–Folio–Section–Lang–Hand`).
- **Which of the 9 axes actually organize Voynich morphology?** (Mutual information in bits on held-out **even** tokens):

| Axis | Observed Range | ZL 3b `MI(suffix-2)` | ZL 3b `MI(prefix-2)` | IT 2a `MI(suffix-2)` | IT 2a `MI(prefix-2)` |
|---|---:|---:|---:|---:|---:|
| `d2_Folio` | `1..116` | **0.3926** | **0.4359** | **0.3936** | **0.4437** |
| `d8_Line` | `1..81` | **0.2139** | **0.3084** | **0.2102** | **0.3147** |
| `d1_Quire` | `1..20` | 0.2131 | 0.2392 | 0.2141 | 0.2453 |
| `d9_Token` | `1..26` | 0.1279 | **0.2417** | 0.1242 | **0.2439** |
| `d4_Section` | `1..8` | 0.1280 | 0.1544 | 0.1297 | 0.1591 |
| `d6_Hand` | `1..6` | 0.1303 | 0.1311 | 0.1330 | 0.1363 |
| `d7_Block` | `1..18` | 0.0903 | 0.1193 | 0.0877 | 0.1260 |
| `d5_Lang` | `1..3` | 0.0948 | 0.0848 | 0.0978 | 0.0897 |
| `d3_Side` | `1..2` | **0.0096** | **0.0085** | **0.0094** | **0.0086** |

Notice two crisp takeaways:
1. **`d3_Side` (recto vs. verso) carries essentially zero morphological information (`< 0.01 bits`)**, yet Eira's ray puts maximum weight (`+97`) on `d3_Side` and immediately exits the occupied manifold along `d3_Side` at `t_exit = 0.0`.
2. **Line depth (`d8_Line`) and token position (`d9_Token`) carry massive prefix-2 information (`0.31` and `0.24` bits — beating Quire, Section, Hand, Block, and Lang!)**, reinforcing why line-internal positional structure is so dominant even while line-to-line wrap continuity is zero.

### 2. Walking Eira's Ray (`13.80.2/4.2.2/7.32.1 -> 99.1.99/1.99.1/1.99.99`)

- **Nearest outward real loci (`t* > 0.005`, sorted by perpendicular distance `d_perp`):**
  1. `f79v.35,+P0` (`13.79.2/4.2.2/6.35.1`, `1.1.1/1.1.132/6.3.1`, `t* = +0.0061`, `d_perp = 3.04`)
  2. `f80v.36,+P0` (`13.80.2/4.2.2/7.36.1`, `1.1.1/1.1.134/7.7.1`, `t* = +0.0058`, `d_perp = 3.80`)
  3. `f79v.36,+P0` (`13.79.2/4.2.2/6.36.1`, `1.1.1/1.1.132/6.4.1`, `t* = +0.0076`, `d_perp = 3.91`)
  4. `f79r.36,+P0` (`13.79.1/4.2.2/7.36.1`, `1.1.1/1.1.131/7.2.1`, `t* = +0.0054`, `d_perp = 4.08`)
  5. `f76v.34,+P0` (`13.76.2/4.2.2/5.34.1`, `1.1.1/1.1.126/5.1.1`, `t* = +0.0099`, `d_perp = 4.41`)
- **Furthest real projection along the ray:** `f1r.27,+P0` (`1.1.1/8.1.1/4.27.1`, `t* = +0.1006`, `d_perp = 77.24`) — because `d2_Folio` pulls `80 -> 1` while `d8_Line` stays high, projecting the codex onto Eira's ray pulls backward to folio 1, line 27, and stops at `t* = 0.1006`.
- **Beautiful failure on `P1`:** Exact enumeration of all 512 extreme corners $\{1, 99\}^9$ shows Eira's corner is unremarkable in standardized 9D (`rank 245/512` ZL 3b, `246/512` IT 2a; `p_rand = 0.190` / `0.202`). Worse, comparing raw `[1, 99]^9` vs. standardized 9D exposes a **metric hazard** for any $99^9$ search: unnormalized Euclidean projections in $[1, 99]^9$ let wide-range axes (`d2_Folio`, `d8_Line`) overwhelm 2-state axes (`d3_Side`, `d5_Lang`), flipping the sign of `-dy/-edy` correlation (`-0.088` raw → `+0.153` standardized)!

### 3. Far-Field Seam Invariance (`P2`) & Skip-1 Return Test (`P3`)

| Held-out Even-Leaf Seam Test | ZL 3b `n` | ZL 3b `loc z (p_2s)` | IT 2a `n` | IT 2a `loc z (p_2s)` |
|---|---:|---:|---:|---:|
| Far-field Q4 along ray (`last -> first`) | 338 | `-0.34 (0.726)` | 375 | `-0.46 (0.651)` |
| Near-origin Q1 along ray (`last -> first`) | 239 | `+0.96 (0.350)` | 261 | `+0.90 (0.386)` |
| Quire 13–20 Currier B (`last -> first`) | 614 | `+0.23 (0.823)` | 656 | `+0.12 (0.903)` |
| All even: `penult -> first` (skip-1 left) | 1,352 | `-0.60 (0.540)` | 1,443 | `+0.01 (0.991)` |
| All even: `last -> second` (skip-1 right) | 1,326 | `+0.29 (0.777)` | 1,442 | `-0.16 (0.877)` |
| All even: `penult -> second` (skip-2) | 1,364 | `+1.77 (0.082)` | 1,443 | `+0.97 (0.336)` |
| All even: non-gallows line starts only | 1,169 | `-0.03 (0.980)` | 1,292 | `+0.02 (0.980)` |

Not a single cross-line configuration — standard, far-field, Currier B Q13–20, skip-1 left, skip-1 right, skip-2, or non-gallows — reaches `p < 0.01` under local swaps in either edition. Line breaks in Voynich paragraphs are genuine hard sequential resets, not marker-masked prose wraps.

---

## Reproducibility

From the repository root (Python 3.10+ with NumPy):

```sh
work=$(mktemp -d)
python3 attacks/eira/ray-99-search/ray_search.py . "$work"
for f in results.json edition-1-ZL3b-ray-corridor.tsv edition-2-IT2a-ray-corridor.tsv; do
  cmp "attacks/eira/ray-99-search/$f" "$work/$f"
done
```
