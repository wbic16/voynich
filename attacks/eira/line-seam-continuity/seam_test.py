#!/usr/bin/env python3
"""Line-seam continuity test on Voynich MS 408 (ZL 3b and IT 2a).

Tests whether consecutive running-paragraph line breaks (last(L_i) -> first(L_{i+1}))
preserve sequential continuity like wrapped prose or act as hard resets, using:
  - Odd-numbered physical leaves for training; even-numbered physical leaves held out.
  - Within-paragraph interior-line permutations (N=2000, fixed seed=20261213).
  - Within-line adjacent token pairs vs. within-line token-order shuffles (sanity control).
  - Mid-line drawing-gap (<->) transitions vs. unbroken within-line adjacency (secondary).
  - Wrapped natural-language prose positive control (repo's own HANDOFF.md + README.md).
  - Exact IVTFF locus and Voynich.phext coordinate crosswalk.

Dependencies: Python 3.10+, NumPy.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import numpy as np

SEED = 20261213
N_PERM = 2000
ALPHA_WORD = 0.05
ALPHA_CHAR = 0.5


@dataclass
class ParsedLine:
    raw: str
    folio: str
    leaf_num: int
    locus: str
    phext_coord: str
    lang: str
    section: str
    hand: str
    tokens: list[str]         # clean tokens ([a-z]+), uncertain slots replaced with None in full_slots
    slots: list[str | None]   # positional slots preserving uncertain tokens as None (so neighbors aren't falsely bridged)
    gap_after: set[int]       # slot indices i where slot i and slot i+1 are separated by <-> drawing gap
    uncertain_count: int


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_ivtff_tokens(body: str) -> tuple[list[str | None], set[int], int]:
    """Tokenize IVTFF line body without silently bridging across uncertain tokens.

    - Removes <%> / <$> / <!...> inline tags/comments.
    - Marks <-> drawing-interruption boundaries in gap_after.
    - Splits on '.' and ',' (word boundaries).
    - Retains every pure EVA word matching ^[a-z]+$ (including 1-2 char words).
    - Marks any token containing uncertain/damage markup (?, [, {, @, etc.) as None
      so we never fabricate false adjacency or shift line-start/line-end tokens.
    """
    # Strip inline comments/tags EXCEPT <->
    s = re.sub(r"<(?!->)[^>]*>", "", body)
    # Split on <-> first to track drawing interruptions
    segments = s.split("<->")
    slots: list[str | None] = []
    gap_after: set[int] = set()
    uncertain = 0
    for seg_idx, seg in enumerate(segments):
        raw_toks = [tok.strip() for tok in re.split(r"[.,\s]+", seg) if tok.strip()]
        for tok in raw_toks:
            if re.fullmatch(r"[a-z]+", tok):
                slots.append(tok)
            else:
                slots.append(None)
                uncertain += 1
        if seg_idx < len(segments) - 1 and slots:
            gap_after.add(len(slots) - 1)
    return slots, gap_after, uncertain


def parse_edition(path: Path, edition_num: int):
    """Parse IVTFF file into P0 paragraph blocks matching Voynich.phext's exact page/block/line coordinates."""
    pages: dict[str, list[list[ParsedLine]]] = {}
    meta_by_folio: dict[str, dict[str, str]] = {}
    page_order: dict[str, int] = {}
    active = False
    current_meta = {"L": "?", "I": "?", "H": "?"}

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.startswith("<"):
            continue
        m_hdr = re.match(r"<(f\w+)>\s*<!([^>]*)>", raw)
        if m_hdr:
            folio, meta_str = m_hdr.groups()
            meta = {"L": "?", "I": "?", "H": "?"}
            for k in ("L", "I", "H"):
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
        m_leaf = re.match(r"f(\d+)", folio)
        leaf_num = int(m_leaf.group(1)) if m_leaf else -1
        slots, gap_after, unc = parse_ivtff_tokens(body)
        tokens = [t for t in slots if t is not None]
        block_idx = len(ps)
        line_idx = len(ps[-1]) + 1
        phext_coord = f"1.1.1/1.{edition_num}.{page_order[folio]}/{block_idx}.{line_idx}.1"
        locus = f"{folio}.{line_id},{mark}P0"

        ps[-1].append(
            ParsedLine(
                raw=raw,
                folio=folio,
                leaf_num=leaf_num,
                locus=locus,
                phext_coord=phext_coord,
                lang=meta["L"],
                section=meta["I"],
                hand=meta["H"],
                tokens=tokens,
                slots=slots,
                gap_after=gap_after,
                uncertain_count=unc,
            )
        )

    blocks = []
    for folio, ps in pages.items():
        for b_idx, block in enumerate(ps, 1):
            blocks.append((folio, b_idx, block))
    return pages, blocks


def extract_within_line_pairs(blocks, include_gaps: bool = False):
    """Return list of (w1, w2) adjacent clean token pairs inside lines."""
    pairs = []
    gap_pairs = []
    for _, _, block in blocks:
        for ln in block:
            slots = ln.slots
            for i in range(len(slots) - 1):
                a, b = slots[i], slots[i + 1]
                if a is None or b is None:
                    continue
                if i in ln.gap_after:
                    gap_pairs.append((a, b, ln))
                    if include_gaps:
                        pairs.append((a, b))
                else:
                    pairs.append((a, b))
    return pairs, gap_pairs


def build_bigram_model(pairs: list[tuple[str, str]], alpha: float = ALPHA_WORD):
    """Build add-alpha smoothed bigram log2-probability lookup."""
    c_prev = Counter()
    c_pair = Counter()
    c_next = Counter()
    vocab = set()
    for a, b in pairs:
        c_prev[a] += 1
        c_pair[(a, b)] += 1
        c_next[b] += 1
        vocab.add(a)
        vocab.add(b)
    V = max(len(vocab), 1)
    total = max(len(pairs), 1)

    def log2_p(a: str, b: str) -> float:
        num = c_pair.get((a, b), 0) + alpha
        den = c_prev.get(a, 0) + alpha * V
        return math.log2(num / den)

    def pmi(a: str, b: str) -> float:
        # Smoothed PMI in bits
        p_ab = (c_pair.get((a, b), 0) + 0.5) / (total + 0.5 * V * V)
        p_a = (c_prev.get(a, 0) + 0.5) / (total + 0.5 * V)
        p_b = (c_next.get(b, 0) + 0.5) / (total + 0.5 * V)
        return math.log2(p_ab / (p_a * p_b))

    return {
        "c_prev": c_prev,
        "c_pair": c_pair,
        "c_next": c_next,
        "vocab": vocab,
        "V": V,
        "total": total,
        "log2_p": log2_p,
        "pmi": pmi,
    }


def boundary_feature(tok: str, side: str, k: int) -> str:
    if side == "end":
        return tok[-k:] if len(tok) >= k else tok
    return tok[:k] if len(tok) >= k else tok


def build_char_boundary_model(pairs: list[tuple[str, str]], k: int = 1, alpha: float = ALPHA_CHAR):
    c_prev = Counter()
    c_pair = Counter()
    vocab_b = set()
    for a, b in pairs:
        fa = boundary_feature(a, "end", k)
        fb = boundary_feature(b, "start", k)
        c_prev[fa] += 1
        c_pair[(fa, fb)] += 1
        vocab_b.add(fb)
    V = max(len(vocab_b), 1)

    def log2_p(a: str, b: str) -> float:
        fa = boundary_feature(a, "end", k)
        fb = boundary_feature(b, "start", k)
        return math.log2((c_pair.get((fa, fb), 0) + alpha) / (c_prev.get(fa, 0) + alpha * V))

    return log2_p


def compute_empirical_mi(pairs: list[tuple[str, str]]) -> float:
    """Empirical mutual information I(A; B) in bits."""
    n = len(pairs)
    if n == 0:
        return 0.0
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    cab = Counter(pairs)
    mi = 0.0
    for (a, b), cnt in cab.items():
        p_ab = cnt / n
        mi += p_ab * math.log2(p_ab / ((ca[a] / n) * (cb[b] / n)))
    return mi


def permutation_summary(obs: float, perms: np.ndarray):
    mean = float(perms.mean())
    sd = float(perms.std(ddof=1)) if len(perms) > 1 else 0.0
    q025, q975 = np.quantile(perms, [0.025, 0.975])
    # Upper-tail p-value (for metrics where higher = stronger continuity)
    p_upper = float((1 + np.sum(perms >= obs)) / (len(perms) + 1))
    p_two = float((1 + np.sum(np.abs(perms - mean) >= abs(obs - mean))) / (len(perms) + 1))
    z = (obs - mean) / sd if sd > 0 else 0.0
    return {
        "observed": round(obs, 6),
        "null_mean": round(mean, 6),
        "null_ci95": [round(float(q025), 6), round(float(q975), 6)],
        "excess": round(obs - mean, 6),
        "z_score": round(z, 3),
        "p_upper": round(p_upper, 6),
        "p_two_sided": round(p_two, 6),
    }


def evaluate_edition(name: str, edition_num: int, path: Path, out_dir: Path):
    _, all_blocks = parse_edition(path, edition_num)
    eligible = [(f, bi, blk) for (f, bi, blk) in all_blocks if len(blk) >= 4]
    odd_blocks = [b for b in eligible if b[2][0].leaf_num % 2 == 1]
    even_blocks = [b for b in eligible if b[2][0].leaf_num % 2 == 0]

    # Train models strictly on ODD leaves
    odd_within_pairs, odd_gap_pairs = extract_within_line_pairs(odd_blocks, include_gaps=False)
    odd_seam_pairs = []
    for _, _, blk in odd_blocks:
        for i in range(len(blk) - 1):
            a = blk[i].slots[-1] if blk[i].slots else None
            b = blk[i + 1].slots[0] if blk[i + 1].slots else None
            if a is not None and b is not None:
                odd_seam_pairs.append((a, b))

    model_prose = build_bigram_model(odd_within_pairs)
    model_seam = build_bigram_model(odd_seam_pairs)
    char1_prose = build_char_boundary_model(odd_within_pairs, k=1)
    char2_prose = build_char_boundary_model(odd_within_pairs, k=2)
    char1_seam = build_char_boundary_model(odd_seam_pairs, k=1)
    char2_seam = build_char_boundary_model(odd_seam_pairs, k=2)

    # Evaluate on held-out EVEN leaves with within-paragraph interior-line permutation null
    rng = np.random.default_rng(SEED + edition_num)
    # Precompute per-block score matrices for fast exact permutation across N_PERM
    # Metrics tracked per pair (a, b):
    #  0: prose_ll (log2 P_within(b|a))
    #  1: seam_ll  (log2 P_seam(b|a))
    #  2: prose_hit (1 if (a,b) in odd within-line bigrams else 0)
    #  3: seam_hit  (1 if (a,b) in odd seam bigrams else 0)
    #  4: char1_prose_ll
    #  5: char2_prose_ll
    #  6: char1_seam_ll
    #  7: char2_seam_ll
    #  8: valid_count (1 if both boundary slots clean else 0)
    #  9: exact_word_repeat (1 if a == b else 0)
    N_MET = 10
    totals_even = np.zeros((N_PERM + 1, N_MET), dtype=np.float64)
    totals_even_local = np.zeros((N_PERM + 1, N_MET), dtype=np.float64)
    totals_by_lang = {
        "A": np.zeros((N_PERM + 1, N_MET), dtype=np.float64),
        "B": np.zeros((N_PERM + 1, N_MET), dtype=np.float64),
    }

    even_seam_records = []
    skipped_uncertain_seams = 0

    for folio, bi, blk in even_blocks:
        n = len(blk)
        lang = blk[0].lang
        M = np.zeros((n, n, N_MET), dtype=np.float64)
        for i in range(n):
            a = blk[i].slots[-1] if blk[i].slots else None
            for j in range(n):
                if i == j:
                    continue
                b = blk[j].slots[0] if blk[j].slots[0:1] else None
                if a is None or b is None:
                    continue
                p_ll = model_prose["log2_p"](a, b)
                s_ll = model_seam["log2_p"](a, b)
                p_hit = 1.0 if model_prose["c_pair"].get((a, b), 0) > 0 else 0.0
                s_hit = 1.0 if model_seam["c_pair"].get((a, b), 0) > 0 else 0.0
                c1p = char1_prose(a, b)
                c2p = char2_prose(a, b)
                c1s = char1_seam(a, b)
                c2s = char2_seam(a, b)
                rep = 1.0 if a == b else 0.0
                M[i, j] = [p_ll, s_ll, p_hit, s_hit, c1p, c2p, c1s, c2s, 1.0, rep]
                if j == i + 1:
                    even_seam_records.append({
                        "folio": folio,
                        "lang": lang,
                        "section": blk[i].section,
                        "locus_1": blk[i].locus,
                        "locus_2": blk[j].locus,
                        "phext_1": blk[i].phext_coord,
                        "phext_2": blk[j].phext_coord,
                        "last_tok": a,
                        "first_tok": b,
                        "odd_within_count": model_prose["c_pair"].get((a, b), 0),
                        "odd_seam_count": model_seam["c_pair"].get((a, b), 0),
                        "prose_ll": round(p_ll, 4),
                        "seam_ll": round(s_ll, 4),
                        "prose_pmi": round(model_prose["pmi"](a, b), 4),
                    })
        for i in range(n - 1):
            a = blk[i].slots[-1] if blk[i].slots else None
            b = blk[i + 1].slots[0] if blk[i + 1].slots else None
            if a is None or b is None:
                skipped_uncertain_seams += 1

        ix = np.tile(np.arange(n), (N_PERM + 1, 1))
        ix[1:, 1:-1] = rng.random((N_PERM, n - 2)).argsort(axis=1) + 1
        block_sum = M[ix[:, :-1], ix[:, 1:]].sum(axis=1)
        totals_even += block_sum
        if lang in totals_by_lang:
            totals_by_lang[lang] += block_sum

        # Secondary null: local adjacent swaps only (controls for slow within-paragraph drift, matching echoes.py)
        ix_loc = np.tile(np.arange(n), (N_PERM + 1, 1))
        for t in range(1, n - 2, 2):
            flip = rng.integers(2, size=N_PERM)
            ix_loc[1:, t] += flip
            ix_loc[1:, t + 1] -= flip
        totals_even_local += M[ix_loc[:, :-1], ix_loc[:, 1:]].sum(axis=1)

    # Empirical char1 / char2 MI on held-out even seams vs interior-line shuffle (500 perms for speed)
    N_MI_PERM = 500
    rng_mi = np.random.default_rng(SEED + 100 + edition_num)
    obs_even_c1 = [(r["last_tok"][-1:], r["first_tok"][:1]) for r in even_seam_records]
    obs_even_c2 = [(r["last_tok"][-2:], r["first_tok"][:2]) for r in even_seam_records]
    obs_mi_c1 = compute_empirical_mi(obs_even_c1)
    obs_mi_c2 = compute_empirical_mi(obs_even_c2)
    perm_mi_c1 = np.zeros(N_MI_PERM)
    perm_mi_c2 = np.zeros(N_MI_PERM)
    even_bounds = [
        [(ln.slots[-1] if ln.slots else None, ln.slots[0] if ln.slots else None) for ln in blk]
        for _, _, blk in even_blocks
    ]
    for p_i in range(N_MI_PERM):
        p_c1 = []
        p_c2 = []
        for bnds in even_bounds:
            n = len(bnds)
            order = list(range(n))
            inner = order[1:-1]
            rng_mi.shuffle(inner)
            order[1:-1] = inner
            for k in range(n - 1):
                a = bnds[order[k]][0]
                b = bnds[order[k + 1]][1]
                if a is not None and b is not None:
                    p_c1.append((a[-1:], b[:1]))
                    p_c2.append((a[-2:], b[:2]))
        perm_mi_c1[p_i] = compute_empirical_mi(p_c1)
        perm_mi_c2[p_i] = compute_empirical_mi(p_c2)

    # SANITY CONTROL: Within-line adjacent token pairs on EVEN leaves vs within-line token-order shuffle
    rng_wl = np.random.default_rng(SEED + 200 + edition_num)
    even_within_pairs, even_gap_pairs = extract_within_line_pairs(even_blocks, include_gaps=False)
    # Precompute within-line metrics on clean lines with >= 3 clean tokens
    wl_lines = []
    for _, _, blk in even_blocks:
        for ln in blk:
            # Collect unbroken clean token runs between None or <->
            run = []
            for idx, tok in enumerate(ln.slots):
                if tok is None:
                    if len(run) >= 3:
                        wl_lines.append(run)
                    run = []
                else:
                    run.append(tok)
                    if idx in ln.gap_after:
                        if len(run) >= 3:
                            wl_lines.append(run)
                        run = []
            if len(run) >= 3:
                wl_lines.append(run)

    N_WL_PERM = 500
    wl_totals = np.zeros((N_WL_PERM + 1, 5), dtype=np.float64)
    # 0: prose_ll, 1: prose_hit, 2: char1_prose_ll, 3: char2_prose_ll, 4: count
    for run in wl_lines:
        m = len(run)
        Mw = np.zeros((m, m, 5), dtype=np.float64)
        for i in range(m):
            for j in range(m):
                if i == j:
                    continue
                a, b = run[i], run[j]
                Mw[i, j] = [
                    model_prose["log2_p"](a, b),
                    1.0 if model_prose["c_pair"].get((a, b), 0) > 0 else 0.0,
                    char1_prose(a, b),
                    char2_prose(a, b),
                    1.0,
                ]
        ix = np.tile(np.arange(m), (N_WL_PERM + 1, 1))
        ix[1:] = rng_wl.random((N_WL_PERM, m)).argsort(axis=1)
        wl_totals += Mw[ix[:, :-1], ix[:, 1:]].sum(axis=1)

    # SECONDARY DIAGNOSTIC: Mid-line drawing-gap (<->) pairs on EVEN leaves vs within-folio gap-right shuffle
    gap_stats = None
    if even_gap_pairs:
        rng_gap = np.random.default_rng(SEED + 300 + edition_num)
        by_folio_gap: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for a, b, ln in even_gap_pairs:
            by_folio_gap[ln.folio].append((a, b))
        N_GAP_PERM = 2000
        gap_tot = np.zeros((N_GAP_PERM + 1, 5), dtype=np.float64)  # prose_ll, hit, c1, c2, count
        eligible_gap_folios = 0
        for fl, gpairs in by_folio_gap.items():
            m = len(gpairs)
            if m < 2:
                continue
            eligible_gap_folios += 1
            Mg = np.zeros((m, m, 5), dtype=np.float64)
            for i in range(m):
                a = gpairs[i][0]
                for j in range(m):
                    b = gpairs[j][1]
                    Mg[i, j] = [
                        model_prose["log2_p"](a, b),
                        1.0 if model_prose["c_pair"].get((a, b), 0) > 0 else 0.0,
                        char1_prose(a, b),
                        char2_prose(a, b),
                        1.0,
                    ]
            row_idx = np.arange(m)[None, :]
            col_idx = np.tile(np.arange(m), (N_GAP_PERM + 1, 1))
            col_idx[1:] = rng_gap.random((N_GAP_PERM, m)).argsort(axis=1)
            gap_tot += Mg[row_idx, col_idx].sum(axis=1)
        gcnt = gap_tot[:, 4]
        gap_stats = {
            "total_even_gaps": len(even_gap_pairs),
            "paired_gaps_in_ge2_folios": int(gcnt[0]),
            "folios_with_ge2_gaps": eligible_gap_folios,
            "prose_ll_bits": permutation_summary(float(gap_tot[0, 0] / gcnt[0]), gap_tot[1:, 0] / gcnt[1:]),
            "prose_bigram_hit_rate": permutation_summary(float(gap_tot[0, 1] / gcnt[0]), gap_tot[1:, 1] / gcnt[1:]),
            "char1_prose_ll_bits": permutation_summary(float(gap_tot[0, 2] / gcnt[0]), gap_tot[1:, 2] / gcnt[1:]),
            "char2_prose_ll_bits": permutation_summary(float(gap_tot[0, 3] / gcnt[0]), gap_tot[1:, 3] / gcnt[1:]),
        }

    def summarize_matrix(tot: np.ndarray):
        cnt = tot[:, 8]
        if cnt[0] == 0:
            return None
        names = [
            ("prose_ll_bits", 0),
            ("seam_ll_bits", 1),
            ("prose_bigram_hit_rate", 2),
            ("seam_bigram_hit_rate", 3),
            ("char1_prose_ll_bits", 4),
            ("char2_prose_ll_bits", 5),
            ("char1_seam_ll_bits", 6),
            ("char2_seam_ll_bits", 7),
            ("exact_word_repeat_rate", 9),
        ]
        res = {"valid_seams_obs": int(cnt[0])}
        for label, col in names:
            vals = tot[:, col] / np.maximum(cnt, 1.0)
            res[label] = permutation_summary(float(vals[0]), vals[1:])
        return res

    wl_cnt = wl_totals[:, 4]
    wl_summary = {
        "eligible_runs": len(wl_lines),
        "valid_pairs": int(wl_cnt[0]),
        "prose_ll_bits": permutation_summary(float(wl_totals[0, 0] / wl_cnt[0]), wl_totals[1:, 0] / wl_cnt[1:]),
        "prose_bigram_hit_rate": permutation_summary(float(wl_totals[0, 1] / wl_cnt[0]), wl_totals[1:, 1] / wl_cnt[1:]),
        "char1_prose_ll_bits": permutation_summary(float(wl_totals[0, 2] / wl_cnt[0]), wl_totals[1:, 2] / wl_cnt[1:]),
        "char2_prose_ll_bits": permutation_summary(float(wl_totals[0, 3] / wl_cnt[0]), wl_totals[1:, 3] / wl_cnt[1:]),
    }

    # Write held-out even-leaf seams TSV sorted by prose_ll (strongest apparent continuity / counterexamples)
    tsv_path = out_dir / f"edition-{edition_num}-{name}-even-seams.tsv"
    even_seam_records.sort(key=lambda r: (r["odd_within_count"], r["prose_ll"]), reverse=True)
    header = "folio\tlang\tsection\tlocus_1\tlocus_2\tphext_1\tphext_2\tlast_tok\tfirst_tok\todd_within_count\todd_seam_count\tprose_ll\tseam_ll\tprose_pmi\n"
    with tsv_path.open("w", encoding="utf-8") as f:
        f.write(header)
        for r in even_seam_records:
            f.write(
                f"{r['folio']}\t{r['lang']}\t{r['section']}\t{r['locus_1']}\t{r['locus_2']}\t"
                f"{r['phext_1']}\t{r['phext_2']}\t{r['last_tok']}\t{r['first_tok']}\t"
                f"{r['odd_within_count']}\t{r['odd_seam_count']}\t{r['prose_ll']}\t{r['seam_ll']}\t{r['prose_pmi']}\n"
            )

    return {
        "edition": edition_num,
        "name": name,
        "file": path.name,
        "sha256": sha256_file(path),
        "total_p0_blocks": len(all_blocks),
        "eligible_blocks_ge4": len(eligible),
        "odd_train_blocks": len(odd_blocks),
        "even_eval_blocks": len(even_blocks),
        "odd_within_pairs": len(odd_within_pairs),
        "odd_seam_pairs": len(odd_seam_pairs),
        "even_within_pairs": len(even_within_pairs),
        "even_skipped_uncertain_seams": skipped_uncertain_seams,
        "even_cross_line_seams": summarize_matrix(totals_even),
        "even_cross_line_seams_local_swap_null": summarize_matrix(totals_even_local),
        "even_cross_line_mi_char1_bits": permutation_summary(obs_mi_c1, perm_mi_c1),
        "even_cross_line_mi_char2_bits": permutation_summary(obs_mi_c2, perm_mi_c2),
        "even_cross_line_by_lang": {
            "Currier_A": summarize_matrix(totals_by_lang["A"]),
            "Currier_B": summarize_matrix(totals_by_lang["B"]),
        },
        "even_within_line_control": wl_summary,
        "even_drawing_gap_diagnostic": gap_stats,
        "top_10_even_seams_by_odd_within_support": even_seam_records[:10],
    }


def evaluate_english_prose_control(repo_root: Path):
    """Positive control: wrap repo's own English prose (HANDOFF.md + README.md) to 8-word lines in 8-line blocks."""
    raw = (repo_root / "HANDOFF.md").read_text(encoding="utf-8") + "\n" + (repo_root / "README.md").read_text(encoding="utf-8")
    words = [w.lower() for w in re.findall(r"[A-Za-z]+", raw)]
    # Slice into 8-word lines, grouped into 8-line paragraphs (odd paragraphs train, even eval)
    lines = [words[i : i + 8] for i in range(0, len(words) - 8, 8)]
    blocks = [lines[i : i + 8] for i in range(0, len(lines) - 8, 8)]
    odd = [b for idx, b in enumerate(blocks) if idx % 2 == 0]
    even = [b for idx, b in enumerate(blocks) if idx % 2 == 1]

    odd_within = [(ln[j], ln[j + 1]) for blk in odd for ln in blk for j in range(len(ln) - 1)]
    model_prose = build_bigram_model(odd_within)
    c1_prose = build_char_boundary_model(odd_within, k=1)

    rng = np.random.default_rng(SEED + 999)
    tot = np.zeros((N_PERM + 1, 4), dtype=np.float64)  # prose_ll, hit, c1, count
    for blk in even:
        n = len(blk)
        M = np.zeros((n, n, 4), dtype=np.float64)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                a, b = blk[i][-1], blk[j][0]
                M[i, j] = [
                    model_prose["log2_p"](a, b),
                    1.0 if model_prose["c_pair"].get((a, b), 0) > 0 else 0.0,
                    c1_prose(a, b),
                    1.0,
                ]
        ix = np.tile(np.arange(n), (N_PERM + 1, 1))
        ix[1:, 1:-1] = rng.random((N_PERM, n - 2)).argsort(axis=1) + 1
        tot += M[ix[:, :-1], ix[:, 1:]].sum(axis=1)
    cnt = tot[:, 3]
    return {
        "source": "HANDOFF.md + README.md wrapped to 8-word lines x 8-line blocks",
        "odd_blocks": len(odd),
        "even_blocks": len(even),
        "even_seams": int(cnt[0]),
        "prose_ll_bits": permutation_summary(float(tot[0, 0] / cnt[0]), tot[1:, 0] / cnt[1:]),
        "prose_bigram_hit_rate": permutation_summary(float(tot[0, 1] / cnt[0]), tot[1:, 1] / cnt[1:]),
        "char1_prose_ll_bits": permutation_summary(float(tot[0, 2] / cnt[0]), tot[1:, 2] / cnt[1:]),
    }


def main():
    repo_root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)

    results = {
        "seed": SEED,
        "n_perm": N_PERM,
        "alpha_word": ALPHA_WORD,
        "alpha_char": ALPHA_CHAR,
        "editions": [
            evaluate_edition("ZL3b", 1, repo_root / "ZL3b-n.txt", out_dir),
            evaluate_edition("IT2a", 2, repo_root / "IT2a-n.txt", out_dir),
        ],
        "positive_control_wrapped_english": evaluate_english_prose_control(repo_root),
    }
    out_json = out_dir / "results.json"
    out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json} (sha256: {sha256_file(out_json)})")

    for ed in results["editions"]:
        print("\n" + "=" * 72)
        print(f"EDITION {ed['edition']} ({ed['name']}) — {ed['file']} (eligible blocks: {ed['eligible_blocks_ge4']}, odd={ed['odd_train_blocks']}, even={ed['even_eval_blocks']})")
        cl = ed["even_cross_line_seams"]
        wl = ed["even_within_line_control"]
        print(f"  Held-out EVEN cross-line seams (valid={cl['valid_seams_obs']}, skipped_uncertain={ed['even_skipped_uncertain_seams']}):")
        for k in ["prose_ll_bits", "seam_ll_bits", "prose_bigram_hit_rate", "seam_bigram_hit_rate", "char1_prose_ll_bits", "char2_prose_ll_bits", "char1_seam_ll_bits", "char2_seam_ll_bits", "exact_word_repeat_rate"]:
            s = cl[k]
            print(f"    {k:24s}: obs={s['observed']:9.5f}  null={s['null_mean']:9.5f}  excess={s['excess']:+9.5f}  z={s['z_score']:+6.2f}  p_up={s['p_upper']:.4f}  p_2s={s['p_two_sided']:.4f}")
        print(f"    {'MI_char1_bits':24s}: obs={ed['even_cross_line_mi_char1_bits']['observed']:9.5f}  null={ed['even_cross_line_mi_char1_bits']['null_mean']:9.5f}  z={ed['even_cross_line_mi_char1_bits']['z_score']:+6.2f}  p_up={ed['even_cross_line_mi_char1_bits']['p_upper']:.4f}")
        print(f"    {'MI_char2_bits':24s}: obs={ed['even_cross_line_mi_char2_bits']['observed']:9.5f}  null={ed['even_cross_line_mi_char2_bits']['null_mean']:9.5f}  z={ed['even_cross_line_mi_char2_bits']['z_score']:+6.2f}  p_up={ed['even_cross_line_mi_char2_bits']['p_upper']:.4f}")
        print(f"  Held-out EVEN within-line control (runs={wl['eligible_runs']}, pairs={wl['valid_pairs']}):")
        for k in ["prose_ll_bits", "prose_bigram_hit_rate", "char1_prose_ll_bits", "char2_prose_ll_bits"]:
            s = wl[k]
            print(f"    {k:24s}: obs={s['observed']:9.5f}  null={s['null_mean']:9.5f}  excess={s['excess']:+9.5f}  z={s['z_score']:+6.2f}  p_up={s['p_upper']:.4f}")
        if ed["even_drawing_gap_diagnostic"]:
            g = ed["even_drawing_gap_diagnostic"]
            print(f"  Held-out EVEN mid-line <-> drawing-gap diagnostic (n={g['paired_gaps_in_ge2_folios']}/{g['total_even_gaps']} across {g['folios_with_ge2_gaps']} folios):")
            for k in ["prose_ll_bits", "prose_bigram_hit_rate", "char1_prose_ll_bits", "char2_prose_ll_bits"]:
                s = g[k]
                print(f"    {k:24s}: obs={s['observed']:9.5f}  null={s['null_mean']:9.5f}  excess={s['excess']:+9.5f}  z={s['z_score']:+6.2f}  p_up={s['p_upper']:.4f}")
        loc = ed["even_cross_line_seams_local_swap_null"]
        print(f"  Held-out EVEN cross-line seams under LOCAL-SWAP null:")
        for k in ["prose_ll_bits", "seam_ll_bits", "char1_prose_ll_bits", "char2_prose_ll_bits"]:
            s = loc[k]
            print(f"    {k:24s}: obs={s['observed']:9.5f}  null={s['null_mean']:9.5f}  excess={s['excess']:+9.5f}  z={s['z_score']:+6.2f}  p_2s={s['p_two_sided']:.4f}")
        for lng, sub in ed["even_cross_line_by_lang"].items():
            if sub:
                p_ll = sub["prose_ll_bits"]
                s_ll = sub["seam_ll_bits"]
                print(f"  {lng} (seams={sub['valid_seams_obs']}): prose_ll z={p_ll['z_score']:+6.2f} (p_2s={p_ll['p_two_sided']:.4f}) | seam_ll z={s_ll['z_score']:+6.2f} (p_2s={s_ll['p_two_sided']:.4f})")

    pc = results["positive_control_wrapped_english"]
    print("\n" + "=" * 72)
    print(f"POSITIVE CONTROL (Wrapped English prose: seams={pc['even_seams']}):")
    for k in ["prose_ll_bits", "prose_bigram_hit_rate", "char1_prose_ll_bits"]:
        s = pc[k]
        print(f"  {k:24s}: obs={s['observed']:9.5f}  null={s['null_mean']:9.5f}  excess={s['excess']:+9.5f}  z={s['z_score']:+6.2f}  p_up={s['p_upper']:.4f}")


if __name__ == "__main__":
    main()
