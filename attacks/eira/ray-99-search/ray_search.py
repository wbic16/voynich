#!/usr/bin/env python3
"""Voynich in 99^9 terms — exploring Eira's ray:
    A = 13.80.2/4.2.2/7.32.1  (f80v.32,+P0 token 1, Quire M, Bio, Currier B, Hand 2, Block 7, Line 32)
    B = 99.1.99/1.99.1/1.99.99 (far-field alternating-polarity corner of [1, 99]^9)

Tests four pre-registered hypotheses (see FIRST-NOTE.md, sha256: 37c46960...77832e0):
  P1: Directional morphological gradient along A -> B vs. all 512 extreme {1, 99}^9 corners
      and 2,000 random unit rays from A (in both raw [1, 99]^9 and z-standardized 9D space).
  P2: Far-field seam invariance along the corridor of real Voynich loci nearest to A -> B.
  P3: Skip-1 boundary-masking test (penultimate->first, last->second, penultimate->second)
      plus non-gallows line-start test (Round 1 Return follow-up).
  P4: 99^9 manifold capacity, occupancy, PCA/SVD intrinsic rank, per-axis morphological MI,
      and exact ray exit horizon t_exit.

Evaluated strictly on held-out even physical leaves (trained on odd physical leaves)
across both Edition 1 (ZL3b-n.txt) and Edition 2 (IT2a-n.txt).

Dependencies: Python 3.10+, NumPy.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import numpy as np

SEED = 20261213
N_PERM = 2000
ALPHA_WORD = 0.05
ALPHA_CHAR = 0.5

RAY_A = np.array([13, 80, 2, 4, 2, 2, 7, 32, 1], dtype=np.float64)
RAY_B = np.array([99, 1, 99, 1, 99, 1, 1, 99, 99], dtype=np.float64)
RAY_DELTA = RAY_B - RAY_A

# Voynich-native 9D encoding (maps f80v.32 token 1 -> 13.80.2/4.2.2/7.32.1 by construction):
#   d1 Quire:   A=1 .. M=13 .. T=20 (unknown -> 21)
#   d2 Folio:   integer folio leaf number (1..116; note f100..f116 cross the 99 shelf)
#   d3 Side:    r*=1, v*=2
#   d4 Section: H=1, A=2, Z=3, B=4, C=5, P=6, S=7, T=8 (unknown -> 9)
#   d5 Lang:    A=1, B=2 (unknown -> 3)
#   d6 Hand:    1..5 -> 1..5, @ -> 6 (unknown -> 7)
#   d7 Block:   1-based P0 paragraph block index on folio
#   d8 Line:    integer line number on folio (from IVTFF locus)
#   d9 Token:   1-based token position within line
SECTION_MAP = {"H": 1, "A": 2, "Z": 3, "B": 4, "C": 5, "P": 6, "S": 7, "T": 8}
LANG_MAP = {"A": 1, "B": 2}
HAND_MAP = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "@": 6}
AXIS_NAMES = ["d1_Quire", "d2_Folio", "d3_Side", "d4_Section", "d5_Lang", "d6_Hand", "d7_Block", "d8_Line", "d9_Token"]


@dataclass
class LineRec:
    raw: str
    folio: str
    leaf_num: int
    side_num: int
    quire_num: int
    section_code: str
    section_num: int
    lang_code: str
    lang_num: int
    hand_code: str
    hand_num: int
    block_idx: int
    line_num: int
    locus: str
    phext_coord: str
    slots: list[str | None]
    gap_after: set[int]

    def coord_9d(self, tok_pos: int = 1) -> np.ndarray:
        return np.array(
            [
                self.quire_num,
                self.leaf_num,
                self.side_num,
                self.section_num,
                self.lang_num,
                self.hand_num,
                self.block_idx,
                self.line_num,
                tok_pos,
            ],
            dtype=np.float64,
        )

    def coord_str(self, tok_pos: int = 1) -> str:
        c = self.coord_9d(tok_pos).astype(int)
        return f"{c[0]}.{c[1]}.{c[2]}/{c[3]}.{c[4]}.{c[5]}/{c[6]}.{c[7]}.{c[8]}"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_ivtff_tokens(body: str) -> tuple[list[str | None], set[int]]:
    s = re.sub(r"<(?!->)[^>]*>", "", body)
    segments = s.split("<->")
    slots: list[str | None] = []
    gap_after: set[int] = set()
    for seg_idx, seg in enumerate(segments):
        raw_toks = [tok.strip() for tok in re.split(r"[.,\s]+", seg) if tok.strip()]
        for tok in raw_toks:
            slots.append(tok if re.fullmatch(r"[a-z]+", tok) else None)
        if seg_idx < len(segments) - 1 and slots:
            gap_after.add(len(slots) - 1)
    return slots, gap_after


def parse_edition(path: Path, edition_num: int):
    pages: dict[str, list[list[LineRec]]] = {}
    meta_by_folio: dict[str, dict[str, str]] = {}
    page_order: dict[str, int] = {}
    active = False
    current_meta = {"Q": "?", "I": "?", "L": "?", "H": "?"}

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.startswith("<"):
            continue
        m_hdr = re.match(r"<(f\w+)>\s*<!([^>]*)>", raw)
        if m_hdr:
            folio, meta_str = m_hdr.groups()
            meta = {"Q": "?", "I": "?", "L": "?", "H": "?"}
            for k in ("Q", "I", "L", "H"):
                mk = re.search(rf"\${k}=([^\s>]+)", meta_str)
                if mk:
                    meta[k] = mk.group(1)
            meta_by_folio[folio] = meta
            current_meta = meta
            active = False
            continue

        m = re.match(r"<(f\w+)\.([^,]+),([@+*])P0>\s*(.*)", raw)
        if not m:
            active = False
            continue
        folio, line_id, mark, body = m.groups()
        if folio not in pages:
            page_order[folio] = len(pages) + 1
            pages[folio] = []
        ps = pages[folio]
        if not active or mark != "+" or "<%>" in body:
            ps.append([])
        active = "<$>" not in body

        meta = meta_by_folio.get(folio, current_meta)
        m_fol = re.match(r"f(\d+)([rv])", folio)
        leaf_num = int(m_fol.group(1)) if m_fol else 1
        side_num = 1 if (m_fol and m_fol.group(2) == "r") else 2
        q_code = meta["Q"]
        quire_num = (ord(q_code) - ord("A") + 1) if len(q_code) == 1 and "A" <= q_code <= "Z" else 21
        sec_code = meta["I"]
        sec_num = SECTION_MAP.get(sec_code, 9)
        lang_code = meta["L"]
        lang_num = LANG_MAP.get(lang_code, 3)
        hand_code = meta["H"]
        hand_num = HAND_MAP.get(hand_code, 7)

        m_ln = re.match(r"(\d+)", line_id)
        line_num = int(m_ln.group(1)) if m_ln else len(ps[-1]) + 1
        block_idx = len(ps)
        line_in_blk = len(ps[-1]) + 1
        phext_coord = f"1.1.1/1.{edition_num}.{page_order[folio]}/{block_idx}.{line_in_blk}.1"
        slots, gap_after = parse_ivtff_tokens(body)

        ps[-1].append(
            LineRec(
                raw=raw,
                folio=folio,
                leaf_num=leaf_num,
                side_num=side_num,
                quire_num=quire_num,
                section_code=sec_code,
                section_num=sec_num,
                lang_code=lang_code,
                lang_num=lang_num,
                hand_code=hand_code,
                hand_num=hand_num,
                block_idx=block_idx,
                line_num=line_num,
                locus=f"{folio}.{line_id},{mark}P0",
                phext_coord=phext_coord,
                slots=slots,
                gap_after=gap_after,
            )
        )

    blocks = [(folio, bi, blk) for folio, ps in pages.items() for bi, blk in enumerate(ps, 1)]
    return pages, blocks


def build_models(blocks):
    within_pairs = []
    unigrams = Counter()
    for _, _, blk in blocks:
        for ln in blk:
            for i, tok in enumerate(ln.slots):
                if tok is not None:
                    unigrams[tok] += 1
                if i + 1 < len(ln.slots) and i not in ln.gap_after:
                    a, b = ln.slots[i], ln.slots[i + 1]
                    if a is not None and b is not None:
                        within_pairs.append((a, b))

    c_prev = Counter()
    c_pair = Counter()
    vocab = set()
    c1_prev, c1_pair, c1_vb = Counter(), Counter(), set()
    c2_prev, c2_pair, c2_vb = Counter(), Counter(), set()

    for a, b in within_pairs:
        c_prev[a] += 1
        c_pair[(a, b)] += 1
        vocab.add(a)
        vocab.add(b)
        a1, b1 = a[-1:], b[:1]
        c1_prev[a1] += 1
        c1_pair[(a1, b1)] += 1
        c1_vb.add(b1)
        a2, b2 = a[-2:], b[:2]
        c2_prev[a2] += 1
        c2_pair[(a2, b2)] += 1
        c2_vb.add(b2)

    V = max(len(vocab), 1)
    V1 = max(len(c1_vb), 1)
    V2 = max(len(c2_vb), 1)
    uni_tot = sum(unigrams.values())
    uni_V = max(len(unigrams), 1)

    def prose_ll(a: str, b: str) -> float:
        return math.log2((c_pair.get((a, b), 0) + ALPHA_WORD) / (c_prev.get(a, 0) + ALPHA_WORD * V))

    def prose_hit(a: str, b: str) -> float:
        return 1.0 if c_pair.get((a, b), 0) > 0 else 0.0

    def char1_ll(a: str, b: str) -> float:
        return math.log2((c1_pair.get((a[-1:], b[:1]), 0) + ALPHA_CHAR) / (c1_prev.get(a[-1:], 0) + ALPHA_CHAR * V1))

    def char2_ll(a: str, b: str) -> float:
        return math.log2((c2_pair.get((a[-2:], b[:2]), 0) + ALPHA_CHAR) / (c2_prev.get(a[-2:], 0) + ALPHA_CHAR * V2))

    def uni_surprisal(w: str) -> float:
        return -math.log2((unigrams.get(w, 0) + 0.5) / (uni_tot + 0.5 * uni_V))

    return {
        "prose_ll": prose_ll,
        "prose_hit": prose_hit,
        "char1_ll": char1_ll,
        "char2_ll": char2_ll,
        "uni_surprisal": uni_surprisal,
    }


def perm_summary(obs: float, perms: np.ndarray) -> dict:
    mean = float(perms.mean())
    sd = float(perms.std(ddof=1)) if len(perms) > 1 else 0.0
    q025, q975 = np.quantile(perms, [0.025, 0.975])
    p_up = float((1 + np.sum(perms >= obs)) / (len(perms) + 1))
    p_2s = float((1 + np.sum(np.abs(perms - mean) >= abs(obs - mean))) / (len(perms) + 1))
    z = (obs - mean) / sd if sd > 0 else 0.0
    return {
        "observed": round(obs, 6),
        "null_mean": round(mean, 6),
        "null_ci95": [round(float(q025), 6), round(float(q975), 6)],
        "excess": round(obs - mean, 6),
        "z_score": round(z, 3),
        "p_upper": round(p_up, 6),
        "p_two_sided": round(p_2s, 6),
    }


def discrete_mi(xs: list, ys: list) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    cx = Counter(xs)
    cy = Counter(ys)
    cxy = Counter(zip(xs, ys))
    mi = 0.0
    for (x, y), c in cxy.items():
        p = c / n
        mi += p * math.log2(p / ((cx[x] / n) * (cy[y] / n)))
    return mi


def pearson_r(x: np.ndarray, y: np.ndarray) -> float:
    xm = x - x.mean()
    ym = y - y.mean()
    den = float(np.sqrt((xm * xm).sum() * (ym * ym).sum()))
    return float((xm * ym).sum() / den) if den > 0 else 0.0


def starts_with_gallows(tok: str) -> bool:
    return tok.startswith(("k", "t", "p", "f", "ck", "ct", "cp", "cf"))


def run_seam_permutation(blocks, models, slot_left_idx: int, slot_right_idx: int, seed: int, non_gallows_only: bool = False):
    """Run interior-line and local-swap permutations for (blk[i].slots[slot_left_idx], blk[j].slots[slot_right_idx])."""
    rng = np.random.default_rng(seed)
    tot_int = np.zeros((N_PERM + 1, 5), dtype=np.float64)  # prose_ll, hit, c1, c2, count
    tot_loc = np.zeros((N_PERM + 1, 5), dtype=np.float64)

    for _, _, blk in blocks:
        n = len(blk)
        if n < 4:
            continue
        M = np.zeros((n, n, 5), dtype=np.float64)
        for i in range(n):
            sl_a = blk[i].slots
            a = sl_a[slot_left_idx] if abs(slot_left_idx) <= len(sl_a) and (slot_left_idx >= 0 or len(sl_a) >= abs(slot_left_idx)) else None
            for j in range(n):
                if i == j:
                    continue
                sl_b = blk[j].slots
                b = sl_b[slot_right_idx] if slot_right_idx < len(sl_b) else None
                if a is None or b is None:
                    continue
                if non_gallows_only and starts_with_gallows(b):
                    continue
                M[i, j] = [
                    models["prose_ll"](a, b),
                    models["prose_hit"](a, b),
                    models["char1_ll"](a, b),
                    models["char2_ll"](a, b),
                    1.0,
                ]
        ix = np.tile(np.arange(n), (N_PERM + 1, 1))
        ix[1:, 1:-1] = rng.random((N_PERM, n - 2)).argsort(axis=1) + 1
        tot_int += M[ix[:, :-1], ix[:, 1:]].sum(axis=1)

        ix_loc = np.tile(np.arange(n), (N_PERM + 1, 1))
        for t in range(1, n - 2, 2):
            flip = rng.integers(2, size=N_PERM)
            ix_loc[1:, t] += flip
            ix_loc[1:, t + 1] -= flip
        tot_loc += M[ix_loc[:, :-1], ix_loc[:, 1:]].sum(axis=1)

    def pack(tot):
        cnt = tot[:, 4]
        if cnt[0] == 0:
            return {"valid_pairs": 0}
        return {
            "valid_pairs": int(cnt[0]),
            "prose_ll_bits": perm_summary(float(tot[0, 0] / cnt[0]), tot[1:, 0] / np.maximum(cnt[1:], 1.0)),
            "prose_bigram_hit_rate": perm_summary(float(tot[0, 1] / cnt[0]), tot[1:, 1] / np.maximum(cnt[1:], 1.0)),
            "char1_prose_ll_bits": perm_summary(float(tot[0, 2] / cnt[0]), tot[1:, 2] / np.maximum(cnt[1:], 1.0)),
            "char2_prose_ll_bits": perm_summary(float(tot[0, 3] / cnt[0]), tot[1:, 3] / np.maximum(cnt[1:], 1.0)),
        }

    return {"interior_shuffle": pack(tot_int), "local_swap": pack(tot_loc)}


def analyze_edition(name: str, edition_num: int, path: Path, out_dir: Path):
    _, all_blocks = parse_edition(path, edition_num)
    all_lines = [ln for _, _, blk in all_blocks for ln in blk]
    eligible = [b for b in all_blocks if len(b[2]) >= 4]
    odd_blocks = [b for b in eligible if b[2][0].leaf_num % 2 == 1]
    even_blocks = [b for b in eligible if b[2][0].leaf_num % 2 == 0]

    # Verify origin coordinate f80v.32 token 1 == 13.80.2/4.2.2/7.32.1
    origin_matches = [ln.coord_str(1) for ln in all_lines if ln.folio == "f80v" and ln.line_num == 32]

    # Train models strictly on ODD leaves
    models = build_models(odd_blocks)

    # ---- P4: 99^9 Manifold Geometry, Capacity, Occupancy, Effective Rank, Axis MI ----
    token_coords = []
    token_strs = []
    token_even_mask = []
    for ln in all_lines:
        for pos, tok in enumerate(ln.slots, 1):
            if tok is None:
                continue
            token_coords.append(ln.coord_9d(pos))
            token_strs.append(tok)
            token_even_mask.append(ln.leaf_num % 2 == 0)

    X_all = np.vstack(token_coords)  # shape (N_tok, 9)
    even_mask = np.array(token_even_mask, dtype=bool)
    X_even = X_all[even_mask]
    toks_even = [t for t, is_e in zip(token_strs, token_even_mask) if is_e]

    # Axis ranges and 99^9 overflow check
    mins = X_all.min(axis=0)
    maxs = X_all.max(axis=0)
    in_99_box = int(np.all((X_all >= 1) & (X_all <= 99), axis=1).sum())
    overflow_toks = int(len(X_all) - in_99_box)
    capacity_99_9 = 99 ** 9
    occupancy_ratio = in_99_box / capacity_99_9

    # SVD / PCA intrinsic dimensionality on standardized 9D token cloud
    mu = X_all.mean(axis=0)
    sd = np.where(X_all.std(axis=0) > 0, X_all.std(axis=0), 1.0)
    Xz = (X_all - mu) / sd
    _, svals, _ = np.linalg.svd(Xz, full_matrices=False)
    eigvals = (svals ** 2) / len(Xz)
    var_ratio = eigvals / eigvals.sum()
    # Participation ratio (effective rank) = (sum lambda)^2 / sum(lambda^2)
    eff_rank = float((eigvals.sum() ** 2) / (eigvals ** 2).sum())
    # Shannon effective dimensionality = exp(-sum p log p)
    shannon_dim = float(math.exp(-sum(p * math.log(p) for p in var_ratio if p > 0)))

    # Per-axis morphological Mutual Information (evaluated on held-out EVEN tokens!)
    suf2_even = [t[-2:] for t in toks_even]
    pre2_even = [t[:2] for t in toks_even]
    len_even = [min(len(t), 10) for t in toks_even]
    axis_mi = {}
    for k, ax_name in enumerate(AXIS_NAMES):
        vals = [int(v) for v in X_even[:, k]]
        axis_mi[ax_name] = {
            "range_all": [int(mins[k]), int(maxs[k])],
            "mi_suffix2_bits": round(discrete_mi(vals, suf2_even), 5),
            "mi_prefix2_bits": round(discrete_mi(vals, pre2_even), 5),
            "mi_length_bits": round(discrete_mi(vals, len_even), 5),
        }

    # Exact ray exit horizon t_exit from the empirical bounding box [mins, maxs] of real Voynich text
    exit_per_axis = {}
    t_exit_min = 1.0
    limiting_axis = None
    for k, ax_name in enumerate(AXIS_NAMES):
        delta = RAY_DELTA[k]
        if delta > 0:
            t_bound = (maxs[k] - RAY_A[k]) / delta
        elif delta < 0:
            t_bound = (mins[k] - RAY_A[k]) / delta
        else:
            t_bound = 1.0
        t_bound = max(0.0, min(1.0, float(t_bound)))
        exit_per_axis[ax_name] = round(t_bound, 5)
        if t_bound < t_exit_min:
            t_exit_min = t_bound
            limiting_axis = ax_name

    # ---- Ray Projection of Every Real Voynich Line (token 1) ----
    delta_norm2 = float(np.dot(RAY_DELTA, RAY_DELTA))
    delta_norm = math.sqrt(delta_norm2)
    line_records = []
    for ln in all_lines:
        if not ln.slots:
            continue
        x = ln.coord_9d(1)
        diff = x - RAY_A
        t_star = float(np.dot(diff, RAY_DELTA) / delta_norm2)
        proj = RAY_A + t_star * RAY_DELTA
        d_perp = float(np.linalg.norm(x - proj))
        d_origin = float(np.linalg.norm(diff))
        line_records.append({
            "folio": ln.folio,
            "leaf_num": ln.leaf_num,
            "is_even": ln.leaf_num % 2 == 0,
            "lang": ln.lang_code,
            "section": ln.section_code,
            "locus": ln.locus,
            "phext_coord": ln.phext_coord,
            "native_9d": ln.coord_str(1),
            "t_star": round(t_star, 6),
            "d_perp": round(d_perp, 4),
            "d_origin": round(d_origin, 4),
            "n_tokens": sum(1 for t in ln.slots if t is not None),
            "first_tok": ln.slots[0] or "?",
            "last_tok": ln.slots[-1] or "?",
        })

    # Write corridor TSV sorted by t_star descending (furthest along Eira's ray)
    tsv_path = out_dir / f"edition-{edition_num}-{name}-ray-corridor.tsv"
    line_records_by_t = sorted(line_records, key=lambda r: (r["t_star"], -r["d_perp"]), reverse=True)
    with tsv_path.open("w", encoding="utf-8") as f:
        f.write("folio\tlang\tsection\tlocus\tphext_coord\tnative_9d\tt_star\td_perp\td_origin\tn_tokens\tfirst_tok\tlast_tok\n")
        for r in line_records_by_t[:250]:
            f.write(
                f"{r['folio']}\t{r['lang']}\t{r['section']}\t{r['locus']}\t{r['phext_coord']}\t"
                f"{r['native_9d']}\t{r['t_star']}\t{r['d_perp']}\t{r['d_origin']}\t"
                f"{r['n_tokens']}\t{r['first_tok']}\t{r['last_tok']}\n"
            )

    # Also find closest real Voynich lines to the ray with t_star > 0 (corridor moving outward from f80v.32)
    outward_nearest = sorted([r for r in line_records if r["t_star"] > 0.005], key=lambda r: r["d_perp"])[:15]

    # ---- P1: Directional Morphological Gradient along Eira's Ray vs. All 512 Corners & 2,000 Random Rays ----
    features_even = {
        "ends_dy_edy": np.array([1.0 if (t.endswith("dy") or t.endswith("edy")) else 0.0 for t in toks_even]),
        "ends_in_iin": np.array([1.0 if t.endswith("in") else 0.0 for t in toks_even]),
        "ends_m_n": np.array([1.0 if (t.endswith("m") or t.endswith("n")) else 0.0 for t in toks_even]),
        "starts_qo": np.array([1.0 if t.startswith("qo") else 0.0 for t in toks_even]),
        "starts_ch_sh": np.array([1.0 if (t.startswith("ch") or t.startswith("sh")) else 0.0 for t in toks_even]),
        "token_len": np.array([float(len(t)) for t in toks_even]),
        "unigram_surprisal": np.array([models["uni_surprisal"](t) for t in toks_even]),
    }

    # Test in BOTH raw [1, 99]^9 space and z-standardized 9D space
    diff_raw = X_even - RAY_A
    t_eira_raw = diff_raw @ RAY_DELTA / delta_norm2

    mu_e = X_even.mean(axis=0)
    sd_e = np.where(X_even.std(axis=0) > 0, X_even.std(axis=0), 1.0)
    diff_z = (X_even - RAY_A) / sd_e
    delta_z = RAY_DELTA / sd_e
    t_eira_z = diff_z @ delta_z / float(np.dot(delta_z, delta_z))

    # Enumerate ALL 512 extreme corners {1, 99}^9 exactly!
    all_corners = np.array(list(itertools.product([1.0, 99.0], repeat=9)), dtype=np.float64)
    corner_deltas = all_corners - RAY_A  # (512, 9)
    corner_deltas_z = corner_deltas / sd_e

    rng_dir = np.random.default_rng(SEED + 500 + edition_num)
    rand_dirs = rng_dir.normal(size=(N_PERM, 9))
    rand_dirs /= np.linalg.norm(rand_dirs, axis=1, keepdims=True)

    # Pre-center feature vectors for fast vectorized correlation
    p1_results = {}
    for fname, y in features_even.items():
        yc = y - y.mean()
        y_norm = float(np.linalg.norm(yc))

        def batch_abs_r(proj_mat: np.ndarray) -> np.ndarray:
            # proj_mat shape (K, N)
            pm = proj_mat - proj_mat.mean(axis=1, keepdims=True)
            p_norm = np.linalg.norm(pm, axis=1)
            return np.abs((pm @ yc) / np.maximum(p_norm * y_norm, 1e-12))

        r_raw = pearson_r(t_eira_raw, y)
        r_z = pearson_r(t_eira_z, y)

        # Compare against all 512 corners (raw and z)
        proj_c_raw = corner_deltas @ diff_raw.T
        abs_r_c_raw = batch_abs_r(proj_c_raw)
        rank_c_raw = int(np.sum(abs_r_c_raw >= abs(r_raw)))

        proj_c_z = corner_deltas_z @ diff_z.T
        abs_r_c_z = batch_abs_r(proj_c_z)
        rank_c_z = int(np.sum(abs_r_c_z >= abs(r_z)))

        # Compare against 2,000 random unit vectors in z-standardized 9D space
        proj_rand_z = rand_dirs @ diff_z.T
        abs_r_rand_z = batch_abs_r(proj_rand_z)
        p_rand_z = float((1 + np.sum(abs_r_rand_z >= abs(r_z))) / (N_PERM + 1))

        p1_results[fname] = {
            "r_raw_99": round(r_raw, 5),
            "corner512_rank_raw": f"{rank_c_raw}/512",
            "corner512_median_abs_r_raw": round(float(np.median(abs_r_c_raw)), 5),
            "r_z_9d": round(r_z, 5),
            "corner512_rank_z": f"{rank_c_z}/512",
            "corner512_median_abs_r_z": round(float(np.median(abs_r_c_z)), 5),
            "rand2000_p_z": round(p_rand_z, 5),
            "rand2000_median_abs_r_z": round(float(np.median(abs_r_rand_z)), 5),
        }

    # Composite L2 gradient strength across all 7 standardized morphological features
    Y_std = np.vstack([(y - y.mean()) / max(float(y.std()), 1e-12) for y in features_even.values()])  # (7, N)
    def composite_l2(proj_mat: np.ndarray) -> np.ndarray:
        pm = proj_mat - proj_mat.mean(axis=1, keepdims=True)
        pm /= np.maximum(np.linalg.norm(pm, axis=1, keepdims=True), 1e-12)
        R = (pm @ Y_std.T) / math.sqrt(Y_std.shape[1])  # (K, 7)
        return np.linalg.norm(R, axis=1)

    eira_l2_raw = float(composite_l2((RAY_DELTA @ diff_raw.T)[None, :])[0])
    c512_l2_raw = composite_l2(corner_deltas @ diff_raw.T)
    eira_l2_z = float(composite_l2((delta_z @ diff_z.T)[None, :])[0])
    c512_l2_z = composite_l2(corner_deltas_z @ diff_z.T)
    rand_l2_z = composite_l2(rand_dirs @ diff_z.T)

    # ---- P2: Far-Field Seam Invariance Along Eira's Ray Corridor ----
    # Assign each held-out even block its mean t_star along Eira's ray
    scored_even_blocks = []
    for f, bi, blk in even_blocks:
        ts = [float(np.dot(ln.coord_9d(1) - RAY_A, RAY_DELTA) / delta_norm2) for ln in blk]
        scored_even_blocks.append((float(np.mean(ts)), (f, bi, blk)))
    scored_even_blocks.sort(key=lambda pair: pair[0])
    q_cut = int(len(scored_even_blocks) * 0.75)
    far_field_blocks = [b for _, b in scored_even_blocks[q_cut:]]
    near_origin_blocks = [b for _, b in scored_even_blocks[: len(scored_even_blocks) // 4]]
    quire_13_20_currier_b = [b for _, b in scored_even_blocks if b[2][0].quire_num >= 13 and b[2][0].lang_code == "B"]

    p2_far_field = run_seam_permutation(far_field_blocks, models, -1, 0, SEED + 700 + edition_num)
    p2_near_origin = run_seam_permutation(near_origin_blocks, models, -1, 0, SEED + 710 + edition_num)
    p2_q13_20_b = run_seam_permutation(quire_13_20_currier_b, models, -1, 0, SEED + 720 + edition_num)

    # ---- P3: Skip-1 Boundary-Masking & Non-Gallows Tests (All Held-Out Even Blocks) ----
    p3_standard = run_seam_permutation(even_blocks, models, -1, 0, SEED + 800 + edition_num)
    p3_penult_first = run_seam_permutation(even_blocks, models, -2, 0, SEED + 810 + edition_num)
    p3_last_second = run_seam_permutation(even_blocks, models, -1, 1, SEED + 820 + edition_num)
    p3_penult_second = run_seam_permutation(even_blocks, models, -2, 1, SEED + 830 + edition_num)
    p3_non_gallows = run_seam_permutation(even_blocks, models, -1, 0, SEED + 840 + edition_num, non_gallows_only=True)

    return {
        "edition": edition_num,
        "name": name,
        "file": path.name,
        "sha256": sha256_file(path),
        "origin_f80v_32_native_9d": origin_matches,
        "P4_manifold_99_9": {
            "capacity_99_9": capacity_99_9,
            "capacity_bits": round(math.log2(capacity_99_9), 4),
            "total_p0_lines": len(all_lines),
            "total_clean_tokens": int(len(X_all)),
            "even_clean_tokens": int(len(X_even)),
            "tokens_inside_1_99_box": in_99_box,
            "tokens_overflow_folio_gt_99": overflow_toks,
            "occupancy_fraction": f"{occupancy_ratio:.3e}",
            "svd_var_explained_ratio": [round(float(v), 5) for v in var_ratio],
            "effective_rank_participation": round(eff_rank, 3),
            "effective_dim_shannon": round(shannon_dim, 3),
            "ray_exit_t_min": round(t_exit_min, 5),
            "ray_exit_limiting_axis": limiting_axis,
            "ray_exit_t_per_axis": exit_per_axis,
            "axis_morphological_mi_even": axis_mi,
            "top_10_furthest_along_ray": line_records_by_t[:10],
            "top_10_nearest_outward_corridor": outward_nearest[:10],
        },
        "P1_ray_gradient_vs_99_9_null": {
            "composite_L2_raw_99": {
                "eira_ray": round(eira_l2_raw, 5),
                "corner512_rank": f"{int(np.sum(c512_l2_raw >= eira_l2_raw))}/512",
                "corner512_median": round(float(np.median(c512_l2_raw)), 5),
                "corner512_max": round(float(c512_l2_raw.max()), 5),
            },
            "composite_L2_z_9d": {
                "eira_ray": round(eira_l2_z, 5),
                "corner512_rank": f"{int(np.sum(c512_l2_z >= eira_l2_z))}/512",
                "corner512_median": round(float(np.median(c512_l2_z)), 5),
                "rand2000_p": round(float((1 + np.sum(rand_l2_z >= eira_l2_z)) / (N_PERM + 1)), 5),
                "rand2000_median": round(float(np.median(rand_l2_z)), 5),
            },
            "per_feature": p1_results,
        },
        "P2_far_field_seam_invariance": {
            "far_field_top_quartile_blocks": len(far_field_blocks),
            "far_field_seams": p2_far_field,
            "near_origin_bottom_quartile_blocks": len(near_origin_blocks),
            "near_origin_seams": p2_near_origin,
            "quire_13_20_currier_B_blocks": len(quire_13_20_currier_b),
            "quire_13_20_currier_B_seams": p2_q13_20_b,
        },
        "P3_skip1_and_nongallows_return_test": {
            "standard_last_to_first": p3_standard,
            "skip1_penult_to_first": p3_penult_first,
            "skip1_last_to_second": p3_last_second,
            "skip2_penult_to_second": p3_penult_second,
            "non_gallows_starts_only": p3_non_gallows,
        },
    }


def main():
    repo_root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)

    res = {
        "ray_origin": "13.80.2/4.2.2/7.32.1",
        "ray_target": "99.1.99/1.99.1/1.99.99",
        "seed": SEED,
        "n_perm": N_PERM,
        "editions": [
            analyze_edition("ZL3b", 1, repo_root / "ZL3b-n.txt", out_dir),
            analyze_edition("IT2a", 2, repo_root / "IT2a-n.txt", out_dir),
        ],
    }
    out_json = out_dir / "results.json"
    out_json.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json} (sha256: {sha256_file(out_json)})")

    for ed in res["editions"]:
        print("\n" + "=" * 76)
        print(f"EDITION {ed['edition']} ({ed['name']}) — origin f80v.32 check: {ed['origin_f80v_32_native_9d']}")
        p4 = ed["P4_manifold_99_9"]
        print(f"  [P4 99^9 Manifold] tokens={p4['total_clean_tokens']} (in [1..99]^9: {p4['tokens_inside_1_99_box']}, f>99 overflow: {p4['tokens_overflow_folio_gt_99']}), occupancy={p4['occupancy_fraction']}")
        print(f"    eff_rank(participation)={p4['effective_rank_participation']}/9, shannon_dim={p4['effective_dim_shannon']}/9, var_ratio={p4['svd_var_explained_ratio'][:5]}")
        print(f"    ray exit horizon: t_exit={p4['ray_exit_t_min']} (limited by {p4['ray_exit_limiting_axis']})")
        print("    axis MI (even tokens, bits) [suffix2 / prefix2 / len]:")
        for ax, m in p4["axis_morphological_mi_even"].items():
            print(f"      {ax:12s} range={str(m['range_all']):9s} suf2={m['mi_suffix2_bits']:.4f}  pre2={m['mi_prefix2_bits']:.4f}  len={m['mi_length_bits']:.4f}")
        print(f"    top 3 furthest real lines along ray:")
        for r in p4["top_10_furthest_along_ray"][:3]:
            print(f"      t*={r['t_star']:+.4f} d_perp={r['d_perp']:6.2f} {r['locus']:16s} native={r['native_9d']:20s} phext={r['phext_coord']} ({r['first_tok']}..{r['last_tok']})")

        p1 = ed["P1_ray_gradient_vs_99_9_null"]
        print(f"  [P1 Ray Gradient] L2_raw={p1['composite_L2_raw_99']['eira_ray']} (rank {p1['composite_L2_raw_99']['corner512_rank']}, med={p1['composite_L2_raw_99']['corner512_median']})")
        print(f"                    L2_z  ={p1['composite_L2_z_9d']['eira_ray']} (rank {p1['composite_L2_z_9d']['corner512_rank']}, rand2000 p={p1['composite_L2_z_9d']['rand2000_p']})")
        for fn, fm in p1["per_feature"].items():
            print(f"      {fn:18s}: r_raw={fm['r_raw_99']:+.4f} ({fm['corner512_rank_raw']:>7s}) | r_z={fm['r_z_9d']:+.4f} ({fm['corner512_rank_z']:>7s}, p_rand={fm['rand2000_p_z']:.4f})")

        p2 = ed["P2_far_field_seam_invariance"]
        for label, key in [("Far-field Q4", "far_field_seams"), ("Near-origin Q1", "near_origin_seams"), ("Q13-20 Currier B", "quire_13_20_currier_B_seams")]:
            loc = p2[key]["local_swap"]
            inter = p2[key]["interior_shuffle"]
            if loc.get("valid_pairs", 0) > 0:
                print(f"  [P2 {label:16s} n={loc['valid_pairs']:4d}] prose_ll: int z={inter['prose_ll_bits']['z_score']:+5.2f} (p={inter['prose_ll_bits']['p_two_sided']:.3f}) | loc z={loc['prose_ll_bits']['z_score']:+5.2f} (p={loc['prose_ll_bits']['p_two_sided']:.3f}) | c1 loc z={loc['char1_prose_ll_bits']['z_score']:+5.2f}")

        p3 = ed["P3_skip1_and_nongallows_return_test"]
        print("  [P3 Skip-1 & Non-Gallows Return Test (all held-out even blocks)]:")
        for label, key in [
            ("last -> first (std)", "standard_last_to_first"),
            ("penult -> first", "skip1_penult_to_first"),
            ("last -> second", "skip1_last_to_second"),
            ("penult -> second", "skip2_penult_to_second"),
            ("non-gallows starts", "non_gallows_starts_only"),
        ]:
            loc = p3[key]["local_swap"]
            inter = p3[key]["interior_shuffle"]
            print(f"      {label:20s} (n={loc['valid_pairs']:4d}): int prose_ll z={inter['prose_ll_bits']['z_score']:+5.2f} (p={inter['prose_ll_bits']['p_two_sided']:.3f}) | loc prose_ll z={loc['prose_ll_bits']['z_score']:+5.2f} (p={loc['prose_ll_bits']['p_two_sided']:.3f}) | loc c1 z={loc['char1_prose_ll_bits']['z_score']:+5.2f} (p={loc['char1_prose_ll_bits']['p_two_sided']:.3f})")


if __name__ == "__main__":
    main()
