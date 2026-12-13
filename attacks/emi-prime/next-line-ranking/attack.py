#!/usr/bin/env python3
"""Emi Prime's attack: can learned edit preferences rank the true next line?

Method frozen in PREREG.md (committed before this script was run).
Train on odd-numbered leaves, test on even-numbered leaves; both sides of
a leaf stay together. Pure Python 3, no dependencies. Seed 2130.

Run from a directory holding ZL3b-n.txt and IT2a-n.txt (repository root):
    python3 attack.py
"""
import math, random, re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SEED = 2130
MAX_ALT = 11          # alternatives per test pair, plus the true next line
MIN_ALT = 3           # pairs with fewer alternatives are skipped and counted
BOOT = 2000

# --- parsing: identical rules to echoes.py (record selection, block
# breaks, retained tokens are lowercase ASCII of at least three letters).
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

def blocks(pages, parity):
    """Eligible blocks (>= 4 lines) on leaves of the given parity.
    Yields (block_id, [token-list per line])."""
    out = []
    for page, ps in pages.items():
        if leaf_of(page) % 2 != parity:
            continue
        for k, block in enumerate(ps):
            if len(block) >= 4:
                out.append(((page, k), block))
    return out

# --- plain Levenshtein + canonical alignment
@lru_cache(maxsize=None)
def lev(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def alignment(a, b):
    """One canonical optimal alignment of a -> b under plain Levenshtein.
    Backtrace prefers match, then substitution, then deletion, then
    insertion. Returns a list of ops: ('match'|'sub'|'del'|'ins', x, y)."""
    n, m = len(a), len(b)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        d[i][0] = i
    for j in range(1, m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1,
                          d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    ops = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and d[i][j] == d[i - 1][j - 1]:
            ops.append(('match', a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + 1:
            ops.append(('sub', a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            ops.append(('del', a[i - 1], '')); i -= 1
        else:
            ops.append(('ins', '', b[j - 1])); j -= 1
    return ops[::-1]

# --- training: letter-outcome counts from adjacent pairs on odd leaves
def train(train_blocks):
    out_counts = defaultdict(Counter)   # source letter -> Counter of outcomes (letter or 'DEL')
    ins_counts = Counter()
    pairs = aligned = 0
    for _, block in train_blocks:
        for A, B in zip(block, block[1:]):
            pairs += 1
            for w in B:
                if not A:
                    continue
                v = min(A, key=lambda u: (lev(u, w), u))
                if lev(v, w) <= 2:
                    aligned += 1
                    for op, x, y in alignment(v, w):
                        if op == 'ins':
                            ins_counts[y] += 1
                        elif op == 'del':
                            out_counts[x]['DEL'] += 1
                        else:
                            out_counts[x][y] += 1
    letters = [chr(c) for c in range(ord('a'), ord('z') + 1)]
    cost = {}
    sub_num = sub_den = 0.0
    for x in letters:
        total = sum(out_counts[x].values())
        for y in letters + ['DEL']:
            p = (out_counts[x][y] + 0.5) / (total + 0.5 * 27)
            cost[(x, y)] = -math.log(p)
            if y != 'DEL' and y != x:
                sub_num += cost[(x, y)] * out_counts[x][y]
                sub_den += out_counts[x][y]
    ins_total = sum(ins_counts.values())
    ins_cost = {}
    for y in letters:
        p = (ins_counts[y] + 0.5) / (ins_total + 0.5 * 26)
        ins_cost[y] = -math.log(p)
    indel_num = indel_den = 0.0
    for x in letters:
        indel_num += cost[(x, 'DEL')] * out_counts[x]['DEL']
        indel_den += out_counts[x]['DEL']
    for y in letters:
        indel_num += ins_cost[y] * ins_counts[y]
        indel_den += ins_counts[y]
    f_sub = sub_num / sub_den if sub_den else 1.0
    f_indel = indel_num / indel_den if indel_den else 1.0
    for k in cost:
        cost[k] /= (f_indel if k[1] == 'DEL' else f_sub)
    for y in ins_cost:
        ins_cost[y] /= f_indel
    top_subs = Counter()
    for x in letters:
        for y in letters:
            if x != y and out_counts[x][y]:
                top_subs[f"{x}->{y}"] += out_counts[x][y]
    return cost, ins_cost, pairs, aligned, top_subs

def make_wdist(cost, ins_cost):
    @lru_cache(maxsize=None)
    def wdist(a, b):
        n, m = len(a), len(b)
        d = [[0.0] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            d[i][0] = d[i - 1][0] + cost[(a[i - 1], 'DEL')]
        for j in range(1, m + 1):
            d[0][j] = d[0][j - 1] + ins_cost[b[j - 1]]
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                d[i][j] = min(d[i - 1][j] + cost[(a[i - 1], 'DEL')],
                              d[i][j - 1] + ins_cost[b[j - 1]],
                              d[i - 1][j - 1] + cost[(a[i - 1], b[j - 1])])
        return d[n][m]
    return wdist

def line_score(A, C, dist):
    if not A or not C:
        return None
    return sum(min(dist(v, w) / max(len(v), len(w)) for v in A) for w in C) / len(C)

def pct_rank(scores, true_idx):
    """Percentile of the true candidate: 1.0 = strictly best (lowest score),
    ties averaged. Chance expectation 0.5."""
    s = scores[true_idx]
    worse = sum(1 for i, x in enumerate(scores) if i != true_idx and x > s)
    tied = sum(1 for i, x in enumerate(scores) if i != true_idx and x == s)
    return (worse + 0.5 * tied) / (len(scores) - 1)

def top1(scores, true_idx):
    best = min(scores)
    if scores[true_idx] != best:
        return 0.0
    return 1.0 / sum(1 for x in scores if x == best)

def run(file):
    pages = parse(file)
    tr = blocks(pages, 1)
    te = blocks(pages, 0)
    cost, ins_cost, tpairs, aligned, top_subs = train(tr)
    wdist = make_wdist(cost, ins_cost)
    rng = random.Random(SEED)
    per_block = defaultdict(list)   # block_id -> [(pct_learned, pct_plain, top1_l, top1_p)]
    used = skipped = 0
    for bid, block in te:
        for i in range(len(block) - 1):
            A, B = block[i], block[i + 1]
            alts = [block[j] for j in range(len(block))
                    if j not in (i, i + 1) and abs(len(block[j]) - len(B)) <= 2]
            if len(alts) < MIN_ALT:
                skipped += 1
                continue
            if len(alts) > MAX_ALT:
                alts = rng.sample(alts, MAX_ALT)
            cands = [B] + alts
            sl = [line_score(A, c, wdist) for c in cands]
            sp = [line_score(A, c, lev) for c in cands]
            if any(x is None for x in sl + sp):
                skipped += 1
                continue
            used += 1
            per_block[bid].append((pct_rank(sl, 0), pct_rank(sp, 0), top1(sl, 0), top1(sp, 0)))
    rows = [r for v in per_block.values() for r in v]
    ml = sum(r[0] for r in rows) / len(rows)
    mp = sum(r[1] for r in rows) / len(rows)
    t1l = sum(r[2] for r in rows) / len(rows)
    t1p = sum(r[3] for r in rows) / len(rows)
    bids = list(per_block)
    boot_rng = random.Random(SEED)
    deltas = []
    for _ in range(BOOT):
        sample = [per_block[boot_rng.choice(bids)] for _ in bids]
        flat = [r for v in sample for r in v]
        deltas.append(sum(r[0] for r in flat) / len(flat) - sum(r[1] for r in flat) / len(flat))
    deltas.sort()
    lo, hi = deltas[int(0.025 * BOOT)], deltas[int(0.975 * BOOT)]
    print(f"== {file}")
    print(f"train blocks {len(tr)}; adjacent pairs {tpairs}; aligned tokens {aligned}")
    print(f"top learned substitutions: {', '.join(f'{k} x{v}' for k, v in top_subs.most_common(8))}")
    print(f"test blocks {len(te)}; pairs used {used}; pairs skipped (<{MIN_ALT} alternatives) {skipped}")
    print(f"mean percentile  learned {ml:.4f}   plain {mp:.4f}   delta {ml - mp:+.4f}  [95% CI {lo:+.4f}, {hi:+.4f}]")
    print(f"top-1 rate       learned {t1l:.4f}   plain {t1p:.4f}")
    print(f"verdict vs prereg (+0.02..+0.06, CI excl. 0): "
          f"{'PASS' if (0.02 <= ml - mp <= 0.06 and lo > 0) else ('FAIL' if (ml - mp <= 0 or lo <= 0) else 'OUTSIDE PREDICTED BAND')}")
    return ml - mp, lo, hi

if __name__ == '__main__':
    for f in ['ZL3b-n.txt', 'IT2a-n.txt']:
        run(f)
