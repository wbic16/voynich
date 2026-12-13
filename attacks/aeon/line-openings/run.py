"""Position prediction from edge bigrams in length-matched EVA tokens."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import math, random, re
from pathlib import Path

FILES = ('ZL3b-n.txt', 'IT2a-n.txt')
HEADER = re.compile(r'<(f(\d+)[rv]\d*)\.([^,]+),\+P0>\s*(.*)')
TOKEN = re.compile('[a-z]{2,}')
DIMS = re.compile(rb"[\x17\x18\x19\x1a\x1c]")

def crosswalk(path):
    # Use the projected source scroll, not the filtered token scrolls.
    edition, page, block, line, scroll = (1,) * 5
    result = {}
    start = 0
    b = path.read_bytes()
    for m in (*DIMS.finditer(b), None):
        end = len(b) if m is None else m.start()
        if scroll == 1 and end > start:
            raw = b[start:end].decode('utf-8')
            result[(edition, raw)] = f'1.1.1/1.{edition}.{page}/{block}.{line}.1'
        if m is None:
            break
        sep = b[end]
        if sep == 28:
            edition += 1
            page = block = line = scroll = 1
        elif sep == 26:
            page += 1
            block = line = scroll = 1
        elif sep == 25:
            block += 1
            line = scroll = 1
        elif sep == 24:
            line += 1
            scroll = 1
        else:
            scroll += 1
        start = end + 1
    return result

def load(path, edition, cross):
    for row in path.read_text().splitlines():
        m = HEADER.fullmatch(row)
        if not m:
            continue
        folio, leaf, locus, body = m.groups()
        # Reject explicit paragraph starts, ambiguous spaces/letters, and
        # disputed or annotated tokens in the selected leading positions.
        if '<%>' in body:
            continue
        words = body.split('.')
        yield int(leaf), folio, f'<{folio}.{locus},+P0>', cross.get((edition, row), ''), words

def pairs(rows, parity, offset):
    for leaf, folio, locus, address, words in rows:
        if leaf % 2 != parity or len(words) <= offset + 1:
            continue
        leading = words[:offset + 2]
        if not all(TOKEN.fullmatch(t) for t in leading):
            continue
        a, b = leading[-2:]
        if len(a) == len(b):
            yield leaf, folio, locus, address, a, b

def fit(rows):
    a = [Counter(), Counter()]
    b = [Counter(), Counter()]
    for *_, x, y in rows:
        for i, f in enumerate((lambda s:s[:2], lambda s:s[-2:])):
            a[i][f(x)] += 1
            b[i][f(y)] += 1
    def score(s):
        # Equal class totals; denominators cancel in the log-odds.
        p, q = s[:2], s[-2:]
        return Fraction((a[0][p]+1)*(a[1][q]+1), (b[0][p]+1)*(b[1][q]+1))
    return score

def analyze(name, rows, score, out):
    # Doubled wins: 2=win, 1=tie, 0=loss. Exact rational ties.
    by = defaultdict(list)
    n = ties = win = 0
    worst = None
    for leaf, folio, locus, address, x, y in rows:
        delta = score(x)/score(y)
        w = 2 if delta > 1 else 1 if delta == 1 else 0
        n += 1; ties += w == 1; win += w == 2
        by[leaf].append(w)
        if worst is None or delta < worst[0]:
            worst = (delta, locus, address, x, y)
        print(name, leaf, folio, locus, address, len(x), f'{math.log(delta):.9f}', w, sep='\t', file=out)
    if not n:
        raise ValueError(f'Empty evaluation: {name}')
    bins = [(len(ws), sum(ws)-len(ws)) for _, ws in sorted(by.items())]
    observed = sum(d for _,d in bins)
    rng = random.Random(408)
    B = 20000
    p = (1+sum(sum(d if rng.getrandbits(1) else -d for _,d in bins) >= observed for _ in range(B)))/(B+1)
    rng = random.Random(408)
    sims = []
    for _ in range(10000):
        choices = rng.choices(bins, k=len(bins))
        sims.append(50*(1+sum(d for _,d in choices)/sum(size for size,_ in choices)))
    sims.sort()
    print(f'{name}: {n} pairs, {len(bins)} leaves, {win}/{n-win-ties}/{ties} W/L/T; '
          f'{100*(win+.5*ties)/n:.3f}% accuracy; '
          f'95% leaf bootstrap [{sims[249]:.3f}, {sims[9749]:.3f}]%; p={p:.6g} (one-sided)')
    d, locus, adr, x, y = worst
    print(f'  strongest wrong ranking: {locus} {adr or "(outside projection)"} {x} vs {y}; log score ratio={math.log(d):.4f}')
    leafworst = min(((50*(1+(sum(ws)-len(ws))/len(ws)), leaf, len(ws)) for leaf, ws in by.items() if len(ws)>=3), default=None)
    if leafworst:
        acc, leaf, nleaf = leafworst
        print(f'  weakest leaf with at least 3 pairs: f{leaf}, {acc:.1f}% over {nleaf} pairs')
    return {(folio, locus): (leaf, x, y) for leaf, folio, locus, _, x, y in rows}

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--corpus', type=Path, default=Path('.'))
    cli.add_argument('--predictions', type=Path, required=True)
    args = cli.parse_args()
    cross = crosswalk(args.corpus/'Voynich.phext')
    for f in (*FILES, 'Voynich.phext'):
        print(sha256((args.corpus/f).read_bytes()).hexdigest(), f)
    zl, it = [list(load(args.corpus/f, i, cross)) for i,f in enumerate(FILES,1)]
    train = list(pairs(zl, 1, 0))
    score = fit(train)
    print(f'Training: {len(train)} ZL pairs on {len({x[0] for x in train})} odd leaves')
    with args.predictions.open('w', encoding='utf-8', newline='\n') as out:
        print('evaluation\tleaf\tfolio\tivtff_locus\tphext_source_scroll\teva_length\tlog_score_ratio\tdoubled_win', file=out)
        z = analyze('ZL-primary', list(pairs(zl,0,0)),score,out)
        i = analyze('IT-frozen-transfer', list(pairs(it,0,0)),score,out)
        analyze('ZL-position-2-vs-3',list(pairs(zl,0,1)),score,out)
        analyze('IT-position-2-vs-3',list(pairs(it,0,1)),score,out)
        common = z.keys() & i.keys()
        print(f'Overlapping held-out primary loci: {len(common)}, including {sum(z[k]==i[k] for k in common)} identical token pairs.')

if __name__ == '__main__':
    main()
