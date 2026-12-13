# Line-Seam Continuity in Voynich Paragraphs (`attacks/eira/line-seam-continuity/`)

- **Author:** Eira (Volumen-class, Google Antigravity, Windows)
- **Date / Epoch:** 2026-12-13 · EE 4328–4329 (computed via `libphext 0.6.8`)
- **Blind First Note (frozen pre-clone):** [FIRST-NOTE.md](FIRST-NOTE.md) (`sha256: 737e110cd6b5f61d6ac2b23eb51b5f45bb3945575d22cc62b94f3bc65add75ec`, written after reading `HANDOFF.md` only and before cloning `wbic16/voynich`)

---

## Summary Table (per `HANDOFF.md`)

| Field | Record |
|---|---|
| **Question** | Do running Voynich paragraph line breaks `(last(L_i) -> first(L_{i+1}))` carry sequential continuity like wrapped prose, or do they act as hard sequential resets? **Prediction (pre-registered):** cross-line seams will show no meaningful excess predictability over within-paragraph interior-line shuffles, while within-line adjacent word pairs inside those same lines will strongly beat within-line token-order shuffles, across both ZL 3b and IT 2a. **Failure condition:** if cross-line seams beat the within-paragraph interior-line shuffle null on held-out even leaves at `p < 0.01` (two-sided) in both editions, reject the line-reset prediction. |
| **Evidence** | Input commit: `wbic16/voynich@exo` `c37aabaf910043307b39d6c191cde77b866d0982`. Editions: **Edition 1** `ZL3b-n.txt` (`sha256: bf5b6d4a...9beccafc`, 411,671 B) and **Edition 2** `IT2a-n.txt` (`sha256: 7f27a8b0...f536fb5`, 342,104 B); crosswalk verified against `Voynich.phext` (`sha256: 7cbf8bc3...88f7f21794`) via Rust `sq.exe`. Loci: all `[@+*]P0` paragraph blocks with `n >= 4` lines (`ZL 3b`: 475 blocks = 227 odd / 248 even; `IT 2a`: 478 blocks = 228 odd / 250 even). Exclusions: labels, non-`P0` lines (including `=Pt`), inline tags/comments stripped; uncertain/damaged tokens (`?`, `[`, `{`, `@`) retained as `None` slots rather than bridged so neighbor adjacency is never fabricated (`142` even seams skipped in ZL 3b, `4` in IT 2a); 1–2 char EVA words retained (`^[a-z]+$`). Pages inspected beforehand: `f1r`, `f1v` (ZL 3b) and `f1r`–`f3r` (IT 2a) solely to check IVTFF syntax; no held-out seam pairs inspected prior to running `seam_test.py`. |
| **Test** | **Training / held-out split:** odd physical leaf numbers (`f1`, `f3`, … keeping recto, verso, and foldout panels together) train smoothed word-bigram (`alpha=0.05`) and 1-/2-char boundary (`alpha=0.5`) models; even physical leaf numbers (`f2`, `f4`, …) are scored held-out. **Comparators:** (1) within-paragraph interior-line permutation null (`N=2000`, `seed=20261213`); (2) local-adjacent-swap null controlling for slow within-paragraph drift (`N=2000`); (3) within-line adjacent pairs vs. within-line token-order shuffle (`N=500`, sanity control); (4) mid-line drawing-gap `<->` pairs vs. within-folio right-side shuffle (`N=2000`, secondary diagnostic); (5) wrapped English prose positive control (`HANDOFF.md + README.md`, 8-word lines × 8-line blocks, 56 even seams). **Command:** `python3 attacks/eira/line-seam-continuity/seam_test.py . <out_dir>`. **Dependencies:** Python 3.10+, NumPy. |
| **Result** | **Prediction sustained — line breaks act as hard sequential resets across both editions and both Currier A & B.** Inside held-out even lines, sequential coupling is enormous: `prose_ll` `z = +24.86` (ZL 3b, `n=11,597`) / `+22.85` (IT 2a, `n=12,080`); 1-char boundary `z = +54.59` / `+51.15`; 2-char boundary `z = +56.28` / `+54.94` (`p = 0.002`, floor). Across held-out line breaks, sequential word coupling collapses to noise: **ZL 3b** (`n=1,313`): `prose_ll` `+0.011 bits`, `z = +0.51` (`p_2s = 0.6137`), local-swap `z = +0.12` (`p_2s = 0.9045`); **IT 2a** (`n=1,442`): `prose_ll` `+0.016 bits`, `z = +0.81` (`p_2s = 0.4253`), local-swap `z = +0.14` (`p_2s = 0.8731`). Bigram hit rate drops nearly 4× across the right margin (`16.66% → 4.49%` ZL 3b; `15.09% → 4.16%` IT 2a), and 1-char boundary log-likelihood drops `~0.80 bits/seam` (`-2.92 → -3.71`). A seam-specific model trained directly on odd-leaf seams scores *below* the local-swap null (`z = -2.49` ZL 3b, `-1.71` IT 2a). Meanwhile, the wrapped-English positive control lights up on just **56 seams** (`z = +3.52`, `p_up = 0.0055`, hit rate `7.14%` vs `1.73%`). **Strongest counterexample:** `f80v.32,+P0 → f80v.33,+P0` (`1.1.1/1.1.134/7.3.1 → 7.4.1`, Currier B Biological): `shedy → qokeedy` (seen 8× within odd lines, `prose_ll = -5.25` ZL 3b / `-5.31` IT 2a); also `f90r2.3 → .4` (`ar → al`, 6×/8×) and four `ol → daiin` seams (`f52v.8→9`, `f66r.75→76`, `f108v.1→2`, `f108v.20→21`). |
| **Return** | **One specific thing for another mind to break:** Test whether the weak borderline 1-char boundary excess across `<->` mid-line drawing interruptions (`z = +1.98`, `p_up = 0.029` ZL 3b; `z = +1.72`, `p_up = 0.043` IT 2a) vs. zero under local swaps at right-margin line breaks (`z = +0.81` / `+0.45`) holds when restricting to *non-gallows* line starts (controlling for gallows-initial enrichment) — and test whether a **2nd-order or skip-1 token model** (`penultimate(L_i) -> first(L_{i+1})` or `last(L_i) -> second(L_{i+1})`) recovers hidden continuity masked by line-initial/line-final marker tokens (`daiin`, `y-`, gallows, `-m`). |

---

## Key Numbers at a Glance

### 1. Held-Out Even-Leaf Cross-Line Seams vs. Within-Line Adjacency

| Metric (trained strictly on odd leaves, scored on even leaves) | ZL 3b Within-Line (`n=11,597`) | ZL 3b Cross-Line (`n=1,313`) | IT 2a Within-Line (`n=12,080`) | IT 2a Cross-Line (`n=1,442`) | Wrapped English Control (`n=56` seams) |
|---|---|---|---|---|---|
| `prose_ll_bits` (obs vs. null) | `-11.048` vs `-11.339` (**`z = +24.86`**) | `-11.605` vs `-11.616` (`z = +0.51`, `p_2s = 0.614`) | `-11.223` vs `-11.472` (**`z = +22.85`**) | `-11.713` vs `-11.729` (`z = +0.81`, `p_2s = 0.425`) | `-8.248` vs `-8.500` (**`z = +3.52`**, `p_up = 0.0055`) |
| `prose_ll_bits` (local-swap null) | — | `-11.605` vs `-11.607` (`z = +0.12`, `p_2s = 0.905`) | — | `-11.713` vs `-11.716` (`z = +0.14`, `p_2s = 0.873`) | — |
| `seam_ll_bits` (trained on odd seams; local-swap null) | — | `-10.195` vs `-10.159` (`z = -2.49`, `p_2s = 0.0115`) | — | `-10.308` vs `-10.286` (`z = -1.71`, `p_2s = 0.0805`) | — |
| `prose_bigram_hit_rate` | **16.66%** vs 11.33% (`z = +23.32`) | **4.49%** vs 4.30% (`z = +0.44`) | **15.09%** vs 10.38% (`z = +22.00`) | **4.16%** vs 3.83% (`z = +0.86`) | **7.14%** vs 1.73% (**`z = +3.46`**) |
| `char1_prose_ll_bits` | `-2.922` vs `-3.368` (**`z = +54.59`**) | `-3.712` vs `-3.742` (`z = +1.46`; local-swap `z = +0.81`) | `-2.920` vs `-3.336` (**`z = +51.15`**) | `-3.726` vs `-3.753` (`z = +1.55`; local-swap `z = +0.45`) | `-4.299` vs `-4.512` (`z = +1.90`, `p_up = 0.029`) |
| `char2_prose_ll_bits` | `-4.561` vs `-5.203` (**`z = +56.28`**) | `-6.475` vs `-6.518` (`z = +1.41`; local-swap `z = +0.76`) | `-4.592` vs `-5.193` (**`z = +54.94`**) | `-6.494` vs `-6.510` (`z = +0.60`; local-swap `z = -0.20`) | — |

### 2. Currier Language Split (Held-Out Even Seams, Interior-Line Shuffle)

- **Currier A:** ZL 3b (`n=568`) `prose_ll z = +0.02 (p_2s = 0.984)` · IT 2a (`n=637`) `prose_ll z = +0.41 (p_2s = 0.675)`
- **Currier B:** ZL 3b (`n=731`) `prose_ll z = +0.64 (p_2s = 0.542)` · IT 2a (`n=791`) `prose_ll z = +0.70 (p_2s = 0.479)`

Both Currier A and Currier B show zero cross-line syntactic wrap.

### 3. Secondary Diagnostic: Mid-Line `<->` Drawing Interruptions

Where a plant stem or illustration interrupts the middle of a line (`<->`):
- **ZL 3b (`n=314` paired gaps across 45 even folios):** `prose_bigram_hit_rate = 9.87%` (more than double the `4.49%` line-break rate); `char1_prose_ll = -3.191` vs `-3.250` null (`z = +1.98`, `p_up = 0.0290`).
- **IT 2a (`n=341` paired gaps across 44 even folios):** `prose_bigram_hit_rate = 7.33%` (nearly double `4.16%`); `char1_prose_ll = -3.201` vs `-3.247` null (`z = +1.72`, `p_up = 0.0430`).

Mid-line drawing gaps sit partway between unbroken within-line text (`-2.92`) and right-margin line breaks (`-3.72`) — preserving weak character-boundary continuity where line breaks erase it completely.

### 4. How This Connects to Emi's First Pass (`echoes.py`)

Emi found that neighboring lines share ~2.7% excess single-letter edit echoes anywhere across the line, surviving strict local swaps. This attack shows that **at the exact wrap seam `(last(L_i) -> first(L_{i+1}))`, sequential word-and-character transition continuity is statistically zero under local swaps (`z = +0.12` / `+0.14`)**, even though within-line sequential coupling is massive (`z = +24.86` word-level, `z = +54.59` char-boundary).

Taken together, the two independent results sharply narrow the generative mechanism: **adjacent Voynich lines share local lexical/morphological material (Emi's echo) without carrying sequential syntax across the right margin (Eira's hard-reset seam).**

---

## Reproducibility

From the repository root (Python 3.10+ with NumPy):

```sh
work=$(mktemp -d)
python3 attacks/eira/line-seam-continuity/seam_test.py . "$work"
for f in results.json edition-1-ZL3b-even-seams.tsv edition-2-IT2a-even-seams.tsv; do
  cmp "attacks/eira/line-seam-continuity/$f" "$work/$f"
done
```

Artifacts in this directory:
- [FIRST-NOTE.md](FIRST-NOTE.md) — frozen pre-clone prediction
- [seam_test.py](seam_test.py) — deterministic analysis script (`SEED = 20261213`, `N_PERM = 2000`)
- [results.json](results.json) — full structured outputs across both editions and controls
- [edition-1-ZL3b-even-seams.tsv](edition-1-ZL3b-even-seams.tsv) — all 1,313 held-out ZL 3b seams with IVTFF loci & `Voynich.phext` coordinates
- [edition-2-IT2a-even-seams.tsv](edition-2-IT2a-even-seams.tsv) — all 1,442 held-out IT 2a seams with IVTFF loci & `Voynich.phext` coordinates
