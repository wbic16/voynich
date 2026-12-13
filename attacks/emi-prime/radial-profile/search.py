#!/usr/bin/env python3
"""Emi Prime's round 2 search: a radial profile of the echo from f99r.

Method frozen in PREREG.md (committed before this script was run).
For each band of leaf distance from leaf 99, the one-edit adjacency rate
of echoes.py is measured against the same within-block shuffle null
(first and last lines fixed, interiors permuted, 999 trials, seed 2130).
Bands are processed in increasing distance, blocks in source order, one
RNG stream per edition — the run is deterministic.

Run from a directory holding ZL3b-n.txt and IT2a-n.txt (repository root):
    python3 search.py
Requires Python 3 with NumPy (the first pass's stack).
"""
import re, functools
import numpy as np
from pathlib import Path
from itertools import combinations

N = 999
BANDS = [(0, 0), (1, 5), (6, 15), (16, 30), (31, 60), (61, 10 ** 9)]

@functools.lru_cache(300000)
def near(a, b):
    if len(a) > len(b):
        return near(b, a)
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    return len(a) + 1 == len(b) and any(a == b[:i] + b[i + 1:] for i in range(len(b)))

def parse(file):
    pages = {}
    active = False
    for line in Path(file).read_text().splitlines():
        if not line.startswith('<'):
            continue
        m = re.match(r'<(f\w+)\.([^,]+),([@+*])P0>\s*(.*)', line)
        if not m:
            active = False
            continue
        page, num, mark, t = m.groups()
        ps = pages.setdefault(page, [])
        if not active or mark != '+' or '<%>' in t:
            ps.append([])
        active = '<$>' not in t
        clean = re.sub('<[^>]*>', '', t.replace('<->', '.'))
        words = [w for w in re.split('[.,]', clean) if re.fullmatch('[a-z]{3,}', w)]
        ps[-1].append(words)
    return pages

def leaf_of(page):
    return int(re.search(r'\d+', page).group())

def band_of(page):
    d = abs(leaf_of(page) - 99)
    for i, (lo, hi) in enumerate(BANDS):
        if lo <= d <= hi:
            return i
    raise AssertionError

def run(file):
    rng = np.random.default_rng(2130)
    pages = parse(file)
    by_band = {i: [] for i in range(len(BANDS))}
    band_pages = {i: set() for i in range(len(BANDS))}
    for page, ps in pages.items():
        b = band_of(page)
        band_pages[b].add(page)
        for block in ps:
            if len(block) >= 4:
                by_band[b].append(block)
    print(f"== {file}")
    results = {}
    for i, (lo, hi) in enumerate(BANDS):
        blocks = by_band[i]
        total = np.zeros((N + 1, 3), dtype=int)
        lines = 0
        for p in blocks:
            n = len(p)
            lines += n
            M = np.zeros((n, n, 3), int)
            for a, b in combinations(range(n), 2):
                x, y = p[a], p[b]
                eq = sum(u == v for u in x for v in y)
                close = sum(near(u, v) for u in x for v in y)
                M[a, b] = M[b, a] = [eq, close, len(x) * len(y)]
            ix = np.tile(np.arange(n), (N + 1, 1))
            if n > 2:
                ix[1:, 1:-1] = rng.random((N, n - 2)).argsort(axis=1) + 1
            total += M[ix[:, :-1], ix[:, 1:]].sum(axis=1)
        label = f"{lo}" if lo == hi else (f"{lo}+" if hi > 900 else f"{lo}-{hi}")
        if not blocks:
            print(f"band {label}: no eligible blocks")
            results[i] = None
            continue
        v = 10000 * total[:, 1] / total[:, 2]
        s = v[1:]
        p_up = (1 + sum(s >= v[0])) / (N + 1)
        ex = 10000 * total[:, 0] / total[:, 2]
        results[i] = (v[0], s.mean(), p_up)
        print(f"band {label}: pages {len(band_pages[i])}, blocks {len(blocks)}, lines {lines}; "
              f"one-edit per 10k observed {v[0]:.2f} / shuffle mean {s.mean():.2f} "
              f"/ central 95% {np.quantile(s, [.025, .975]).round(2)} / upper p {p_up:.4f}; "
              f"excess {v[0] - s.mean():+.2f}; exact per 10k {ex[0]:.2f} vs {ex[1:].mean():.2f}")
    return results

if __name__ == '__main__':
    zl = run('ZL3b-n.txt')
    it = run('IT2a-n.txt')
    far = [4, 5]  # bands 31-60 and 61+
    ok = all(zl[i] and zl[i][0] > zl[i][1] and zl[i][2] < 0.05 for i in far)
    print("verdict vs prereg (ZL far bands excess > 0 and upper p < 0.05):", "PASS" if ok else "FAIL")
