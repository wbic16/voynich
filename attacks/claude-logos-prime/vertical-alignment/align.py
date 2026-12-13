#!/usr/bin/env python3
"""Vertical alignment of near-copies between lines (see PREREG.md).

Pure Python 3, no dependencies. Usage, from the repository root:
    python3 attacks/claude-logos-prime/vertical-alignment/align.py [--comma-joins]
"""
import random
import re
import sys
from collections import defaultdict

SEED = 20261213
BOOT = 10000
PERM = 2000
EDITIONS = [("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")]

LOCUS = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.(\d+),([@+*=&~\-])P([^>]*)>\s*(.*)$")


def clean_tokens(text, comma_joins=False):
    text = re.sub(r"<[^>]*>", "", text)               # comments, markers, <$>, <%>, <->
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)  # [a:b] -> a (first reading)
    text = re.sub(r"\[([^\]]*)\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    if comma_joins:
        text = text.replace(",", "")
    toks = re.split(r"[.,]", text)
    out = []
    for t in toks:
        t = t.strip()
        if not t or any(c in t for c in "?*!"):
            out.append(None)                         # keep the slot: positions stay true
        else:
            out.append(t)
    return out


def load(path, comma_joins=False):
    pages = defaultdict(list)                        # page -> [token list per line, file order]
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = LOCUS.match(raw.rstrip("\n"))
            if not m:
                continue
            page, _line, _kind, _p, text = m.groups()
            toks = clean_tokens(text, comma_joins)
            if len([t for t in toks if t]) < 4:
                continue
            pages[page].append(toks)
    return pages


def lev1(a, b):
    """True iff Levenshtein distance is exactly 1."""
    if a == b:
        return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def interior(toks):
    n = len(toks)
    return [((i + 0.5) / n, t) for i, t in enumerate(toks) if 0 < i < n - 1 and t]


def page_pairs(lines, dmin, dmax, exact=False):
    """List of |dp| for qualifying pairs between lines dmin..dmax apart on one page."""
    out = []
    ints = [interior(l) for l in lines]
    for a in range(len(lines)):
        for d in range(dmin, dmax + 1):
            b = a + d
            if b >= len(lines):
                break
            for pa, ta in ints[a]:
                for pb, tb in ints[b]:
                    if (ta == tb) if exact else lev1(ta, tb):
                        out.append(abs(pa - pb))
    return out


def mean(x):
    return sum(x) / len(x) if x else float("nan")


def analyse(name, pages, exact, rng):
    near = {p: page_pairs(ls, 1, 1, exact) for p, ls in pages.items()}
    far = {p: page_pairs(ls, 3, 6, exact) for p, ls in pages.items()}
    keys = sorted(pages)
    all_near = [x for k in keys for x in near[k]]
    all_far = [x for k in keys for x in far[k]]
    delta = mean(all_far) - mean(all_near)
    boots = []
    for _ in range(BOOT):
        s = [rng.choice(keys) for _ in keys]
        n = [x for k in s for x in near[k]]
        f = [x for k in s for x in far[k]]
        if n and f:
            boots.append(mean(f) - mean(n))
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    # secondary: within-line permutation null for distance 1
    perm = []
    for _ in range(PERM):
        vals = []
        for k in keys:
            ls = pages[k]
            shuffled = []
            for l in ls:
                n = len(l)
                inner = l[1:n - 1]
                rng.shuffle(inner)
                shuffled.append([l[0]] + inner + [l[-1]])
            vals.extend(page_pairs(shuffled, 1, 1, exact))
        perm.append(mean(vals))
    obs = mean(all_near)
    p_perm = (1 + sum(v <= obs for v in perm)) / (1 + len(perm))
    return {
        "edition": name, "kind": "exact" if exact else "one-edit",
        "pages": len(keys), "n_near": len(all_near), "n_far": len(all_far),
        "mean_near": obs, "mean_far": mean(all_far), "delta": delta,
        "ci95": (lo, hi), "perm_null_mean": mean(perm), "p_perm_le": p_perm,
    }


def main():
    comma_joins = "--comma-joins" in sys.argv
    rng = random.Random(SEED)
    print(f"# vertical alignment  seed={SEED} boot={BOOT} perm={PERM} comma_joins={comma_joins}")
    print("edition\tkind\tpages\tn_d1\tn_d3-6\tmean|dp|_d1\tmean|dp|_d3-6\tdelta\tci95_lo\tci95_hi\tperm_null_d1\tp_perm")
    for name, path in EDITIONS:
        pages = load(path, comma_joins)
        for exact in (False, True):
            r = analyse(name, pages, exact, rng)
            print("\t".join(str(v) for v in [
                r["edition"], r["kind"], r["pages"], r["n_near"], r["n_far"],
                f"{r['mean_near']:.4f}", f"{r['mean_far']:.4f}", f"{r['delta']:+.4f}",
                f"{r['ci95'][0]:+.4f}", f"{r['ci95'][1]:+.4f}",
                f"{r['perm_null_mean']:.4f}", f"{r['p_perm_le']:.4f}"]))
            sys.stdout.flush()


if __name__ == "__main__":
    main()
