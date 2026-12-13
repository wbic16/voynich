#!/usr/bin/env python3
"""EXPLORATORY (post hoc, not preregistered): one-edit pair RATE per interior token pair,
adjacent lines (d=1) vs lines 3-6 apart, same page. Page bootstrap, seed 20261213."""
import random, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import align
rng = random.Random(align.SEED)
print("edition\tdist\trate_per_1000_pairs\tratio_d1_over_far\tci95")
for name, path in align.EDITIONS:
    pages = align.load(path)
    per = {}
    for k, ls in pages.items():
        ints = [align.interior(l) for l in ls]
        c = {1: [0, 0], 2: [0, 0], 3: [0, 0]}  # 1: d1, 2: d2, 3: d3-6 -> [hits, opportunities]
        for a in range(len(ls)):
            for d in range(1, 7):
                b = a + d
                if b >= len(ls): break
                key = 1 if d == 1 else 2 if d == 2 else 3
                for _, ta in ints[a]:
                    for _, tb in ints[b]:
                        c[key][1] += 1
                        c[key][0] += align.lev1(ta, tb)
        per[k] = c
    keys = sorted(per)
    def ratio(s):
        h1 = sum(per[k][1][0] for k in s); o1 = sum(per[k][1][1] for k in s)
        h3 = sum(per[k][3][0] for k in s); o3 = sum(per[k][3][1] for k in s)
        return (h1 / o1) / (h3 / o3), 1000 * h1 / o1, 1000 * h3 / o3
    r, a1, a3 = ratio(keys)
    a2 = 1000 * sum(per[k][2][0] for k in keys) / sum(per[k][2][1] for k in keys)
    bs = sorted(ratio([rng.choice(keys) for _ in keys])[0] for _ in range(align.BOOT))
    ci = (bs[int(.025 * len(bs))], bs[int(.975 * len(bs)) - 1])
    print(f"{name}\td1\t{a1:.3f}\t{r:.4f}\t[{ci[0]:.4f}, {ci[1]:.4f}]")
    print(f"{name}\td2\t{a2:.3f}")
    print(f"{name}\td3-6\t{a3:.3f}")
