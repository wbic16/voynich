#!/usr/bin/env python3
"""Round 2: page-turn memory along 1.1.1/1.1.1/1.1.1 -> 99.99.99/99.99.99/1.1.1 (see PREREG.md).

Pure Python 3, no dependencies. From the repository root:
    python3 attacks/claude-logos-prime/page-turn-memory/pageturn.py
"""
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vertical-alignment"))
import align  # noqa: E402  (round 1: clean_tokens, lev1, SEED, BOOT, EDITIONS)

SEED, BOOT = align.SEED, align.BOOT
PAGE_HDR = re.compile(r"^<(f\d+[rv]\d*)>\s+<!([^>]*)>")
PAGE_OK = re.compile(r"^f(\d+)([rv])$")
LOCUS = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([@+*=&~\-])P([^>]*)>\s*(.*)$")


def load(path):
    """Ordered list of pages: dict(name, leaf, side, quire, lines=[tokens...])."""
    pages, by = [], {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            h = PAGE_HDR.match(raw)
            if h:
                name, tags = h.groups()
                meta = dict(re.findall(r"\$(\w)=(\S+)", tags))
                pg = {"name": name, "meta": meta, "lines": []}
                pages.append(pg)
                by[name] = pg
                continue
            m = LOCUS.match(raw)
            if m and m.group(1) in by:
                toks = [t for t in align.clean_tokens(m.group(5)) if t]
                if toks:
                    by[m.group(1)]["lines"].append(toks)
    out = []
    for pg in pages:
        m = PAGE_OK.match(pg["name"])
        if not m or int(m.group(1)) > 99 or not pg["lines"] or len(pg["lines"][0]) < 2:
            continue
        out.append({"name": pg["name"], "leaf": int(m.group(1)), "side": 1 if m.group(2) == "r" else 2,
                    "quire": pg["meta"].get("Q", "?"), "lines": pg["lines"]})
    return out


def predecessor(leaf, side):
    return (leaf, 1) if side == 2 else (leaf - 1, 2)


def pairs(a_tokens, b_lines):
    hits = opp = 0
    for ta in a_tokens:
        for line in b_lines:
            for tb in line:
                opp += 1
                hits += align.lev1(ta, tb)
    return hits, opp


def native(pg):
    q = ord(pg["quire"]) - 64 if re.fullmatch("[A-Z]", pg["quire"]) else 0
    return f"{q}.{pg['leaf']}.{pg['side']}/*.*.*/1.1.1"


def boot_ratio(rng, items_num, items_den):
    """items_*: dict target -> (hits, opp). Ratio of pooled rates; bootstrap over targets in num."""
    keys = sorted(items_num)
    def ratio(ks):
        hn = sum(items_num[k][0] for k in ks); on = sum(items_num[k][1] for k in ks)
        hd = sum(items_den[k][0] for k in ks if k in items_den); od = sum(items_den[k][1] for k in ks if k in items_den)
        return (hn / on) / (hd / od) if on and od and hd else float("nan")
    r = ratio(keys)
    bs = sorted(x for x in (ratio([rng.choice(keys) for _ in keys]) for _ in range(BOOT)) if x == x)
    return r, (bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]), len(keys)


def main():
    rng = random.Random(SEED)
    for ed, path in align.EDITIONS:
        pages = load(path)
        idx = {(p["leaf"], p["side"]): i for i, p in enumerate(pages)}
        k1, far, gap = {}, {}, {}
        inq, crossq = {}, {}
        junctions = []
        for i, pg in enumerate(pages):
            opening = pg["lines"][0]
            j = idx.get(predecessor(pg["leaf"], pg["side"]))
            if j is not None and j == i - 1:
                h, o = pairs(opening, pages[j]["lines"][-3:])
                k1[i] = (h, o)
                (inq if pages[j]["quire"] == pg["quire"] else crossq)[i] = (h, o)
                junctions.append((h / o if o else 0, h, o, pages[j]["name"], pg["name"], native(pg)))
            elif i > 0:
                gap[i] = pairs(opening, pages[i - 1]["lines"][-3:])
            fh = fo = 0
            for k in range(3, 7):
                if i - k >= 0:
                    h, o = pairs(opening, pages[i - k]["lines"][-3:])
                    fh += h; fo += o
            if fo:
                far[i] = (fh, fo)
        k1 = {i: v for i, v in k1.items() if i in far}
        r, ci, n = boot_ratio(rng, k1, far)
        rate = lambda d: 1000 * sum(v[0] for v in d.values()) / max(1, sum(v[1] for v in d.values()))
        print(f"== {ed}  eligible pages={len(pages)}  k=1 junctions={n}")
        print(f"PRIMARY  R = rate(k=1)/rate(k=3..6) = {r:.4f}  95% CI [{ci[0]:.4f}, {ci[1]:.4f}]"
              f"   rates per 1000: k1={rate(k1):.3f}  k3-6={rate({i: far[i] for i in k1}):.3f}")
        print(f"(a) gap junctions n={len(gap)} rate={rate(gap):.3f}")
        print(f"(b) k1 within quire n={len(inq)} rate={rate(inq):.3f} | across quire n={len(crossq)} rate={rate(crossq):.3f}")
        near_in, far_in = {}, {}
        for i, pg in enumerate(pages):
            L = pg["lines"]
            if len(L) >= 9:
                near_in[i] = pairs(L[0], L[1:4]); far_in[i] = pairs(L[0], L[7:])
        rin, ciin, nin = boot_ratio(rng, near_in, far_in)
        print(f"(c) within page, lines 2-4 vs 8+: n={nin} rate {rate(near_in):.3f} vs {rate(far_in):.3f}  ratio {rin:.4f} [{ciin[0]:.4f}, {ciin[1]:.4f}]")
        junctions.sort(reverse=True)
        print("(d) top 10 page turns (rate/1000, hits/opp, prev -> page, native):")
        for x in junctions[:10]:
            print(f"    {1000 * x[0]:7.2f}  {x[1]:3d}/{x[2]:<5d} {x[3]:>5} -> {x[4]:<5} {x[5]}")
        print("    bottom 10:")
        for x in junctions[-10:]:
            print(f"    {1000 * x[0]:7.2f}  {x[1]:3d}/{x[2]:<5d} {x[3]:>5} -> {x[4]:<5} {x[5]}")
        origin = pages[0]["lines"][0]
        bands = {}
        for i, pg in enumerate(pages[1:], 1):
            b = min(i // 20, 9)
            h, o = pairs(origin, [pg["lines"][0]])
            bands.setdefault(b, [0, 0]); bands[b][0] += h; bands[b][1] += o
        print("(e) one-edit rate vs f1r opening line, by distance band (20 pages):",
              " ".join(f"{b * 20}+:{1000 * h / o:.1f}" for b, (h, o) in sorted(bands.items())))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
