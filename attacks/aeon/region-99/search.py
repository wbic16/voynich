"""Audit a sparse 99^9 region and test cross-Currier line-opening transfer."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import importlib.util
import math
import random
import re

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('line_openings', HERE.parent / 'line-openings/run.py')
opening = importlib.util.module_from_spec(spec)
spec.loader.exec_module(opening)

LOW = (1, 8, 2, 2, 1, 1, 3, 4, 1)
HIGH = (99, 1, 99, 99, 1, 1, 99, 99, 1)
FILES = ('ZL3b-n.txt', 'IT2a-n.txt', 'Voynich.phext')
DELIMS = bytes([1, 31, 30, 29, 28, 26, 25, 24, 23])
SPLIT = re.compile(rb'[\x01\x17-\x1a\x1c-\x1f]')
FOLIO = re.compile(r'f(\d+)([rv])\d*')
CODE = re.compile(r'<(f\w+)>\s+<!([^>]+)>')
LOCUS = re.compile(rb'^<(f\w+)\.([^,]+),([^>]+)>')
LANGS = 'AB'


def rank(addr):
    n = 0
    for d in addr:
        if not 1 <= d <= 99:
            raise ValueError(f'Out of grid: {addr}')
        n = 99*n + d-1
    return n


def fmt(addr):
    return '/'.join('.'.join(map(str, addr[i:i+3])) for i in (0, 3, 6))


def scan_phext(data):
    addr = [1]*9
    start = 0
    for m in SPLIT.finditer(data):
        end = m.start()
        if end > start:
            yield tuple(addr), data[start:end]
        axis = DELIMS.index(data[end])
        addr[axis] += 1
        addr[axis+1:] = [1]*(8-axis)
        start = m.end()
    if start < len(data):
        yield tuple(addr), data[start:]


def inventory(data):
    index, n, anchors = {}, 0, []
    for addr, value in scan_phext(data):
        is_native = LOW <= addr <= HIGH and max(addr) <= 99
        if is_native:
            n += 1
            anchors.append((addr, LOCUS.match(value) is not None))
        if addr[:4] != (1, 1, 1, 1) or addr[4] not in (1, 2) or addr[-1] != 1:
            continue
        # Source-scroll prefix survives the two appended Round 1 notes.
        m = LOCUS.match(value)
        if m:
            edition = addr[4]
            key = (edition, value[:m.end()].decode().split(',', 1)[0][1:])
            if key in index:
                raise ValueError(f'Duplicate projected locus: {key}')
            index[key] = addr
    return index, n, anchors


def metadata(path):
    out = {}
    for row in path.read_text().splitlines():
        m = CODE.fullmatch(row)
        if not m:
            continue
        folio, tags = m.groups()
        if folio in out:
            raise ValueError(f'Duplicate page: {folio}')
        out[folio] = dict(re.findall(r'\$(\w)=([^\s]+)', tags))
    return out


def region_status(folio, tags, zl_projected):
    m = FOLIO.fullmatch(folio)
    if not m:
        return 'non-numeric folio'
    leaf = int(m[1])
    if not 1 <= leaf <= 99:
        return 'folio outside 1..99'
    if not tags or not re.fullmatch('[A-Z]', tags.get('Q', '')):
        return 'no ZL quire'
    prefix = (ord(tags['Q'])-64, leaf, 1 if m[2] == 'r' else 2)
    if prefix < LOW[:3] or prefix > HIGH[:3]:
        return 'outside region'
    if prefix == LOW[:3]:
        if tags.get('I') != 'H' or tags.get('L') != 'A' or tags.get('H') != '1':
            return 'unresolved boundary metadata'
        if zl_projected is None:
            return 'unresolved boundary locus'
        addr = prefix + (2, 1, 1) + zl_projected[6:]
        if addr < LOW:
            return 'before boundary line'
    if tags.get('L') not in ('A', 'B'):
        return 'no explicit Currier A/B'
    return 'eligible'


def bounds(xs):
    xs.sort()
    return xs[249], xs[9749]


def evaluate(rows, cross, same):
    bins, details = defaultdict(list), []
    for leaf, folio, locus, address, x, y in rows:
        delta = cross(x)/cross(y)
        base = same(x)/same(y)
        w = 2 if delta > 1 else 1 if delta == 1 else 0
        s = 2 if base > 1 else 1 if base == 1 else 0
        bins[leaf].append((w, s))
        details.append((leaf, folio, locus, address, x, y, delta, w, s))
    bins = [(len(p), sum(x for x, _ in p), sum(y for _, y in p))
            for _, p in sorted(bins.items())]
    if not bins:
        raise ValueError('No eligible test pairs')
    n, cross_total, same_total = map(sum, zip(*bins))
    rng = random.Random(408)
    boot, paired = [], []
    for _ in range(10000):
        count, c, s = map(sum, zip(*rng.choices(bins, k=len(bins))))
        boot.append(50*c/count)
        paired.append(50*(c-s)/count)
    return 50*cross_total/n, 50*same_total/n, bounds(boot), bounds(paired), len(bins), details


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--corpus', type=Path, default=Path('.'))
    ap.add_argument('--scores', required=True, type=Path)
    args = ap.parse_args()
    for name in FILES:
        print(sha256((args.corpus/name).read_bytes()).hexdigest(), name)
    print(f'99^9 = {99**9:,}; inclusive lexicographic span = {rank(HIGH)-rank(LOW)+1:,} possible addresses')
    projection, occupied, anchors = inventory((args.corpus/FILES[-1]).read_bytes())
    print(f'Native interval directly occupied in shared Phext: {occupied} nonempty scrolls')
    for addr, raw in anchors:
        print(f'  {fmt(addr)}: {"IVTFF source" if raw else "non-source scroll"}')
    tags = metadata(args.corpus/FILES[0])
    split = defaultdict(list)
    for ed, name in enumerate(FILES[:2], 1):
        rejected, kept, sides = Counter(), Counter(), defaultdict(set)
        for row in opening.load(args.corpus/name, ed, {}):
            leaf, folio, rawid, _, words = row
            loc = rawid.split(',', 1)[0][1:]
            status = region_status(folio, tags.get(folio), projection.get((1, loc)))
            if status != 'eligible':
                rejected[status] += 1
                continue
            addr = projection.get((ed, loc))
            if addr is None:
                raise ValueError(f'No source-scroll crosswalk for {ed}, {loc}')
            lang = tags[folio]['L']
            kept[lang] += 1
            sides[lang].add(folio)
            split[ed, lang, leaf % 2].extend(opening.pairs(
                [(leaf, folio, rawid, fmt(addr), words)], leaf % 2, 0))
        print(f'{name}: candidate continuing rows A={kept["A"]} / {len(sides["A"])} panels, '
              f'B={kept["B"]} / {len(sides["B"])} panels')
        print('  excluded before token eligibility: ' +
              ', '.join(f'{k}={v}' for k, v in sorted(rejected.items())))
    fits = {}
    for lang in LANGS:
        rows = split[1, lang, 1]
        if not rows:
            raise ValueError(f'No calibration rows for Currier {lang}')
        print(f'ZL odd {lang} fit: {len(rows)} pairs on {len({p[0] for p in rows})} leaves')
        fits[lang] = opening.fit(rows)

    passed = []
    with args.scores.open('w', encoding='utf-8', newline='') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow(['edition', 'test_currier', 'leaf', 'folio_panel', 'ivtff_locus',
                      'storage_source_scroll', 'first', 'second', 'log_cross_ratio',
                      'cross_doubled_win', 'same_doubled_win'])
        for ed, name in enumerate(FILES[:2], 1):
            for lang in LANGS:
                other = 'A' if lang == 'B' else 'B'
                cross, same, ci, diff, leaves, detail = evaluate(
                    split[ed, lang, 0], fits[other], fits[lang])
                gate = cross >= 60 and ci[0] > 50
                passed.append(gate)
                counts = Counter(d[-2] for d in detail)
                print(f'{name}, fit {other} -> test {lang}: {len(detail)} pairs on {leaves} leaves; '
                      f'{counts[2]}/{counts[0]}/{counts[1]} W/L/T; '
                      f'cross {cross:.2f}% [95% CI {ci[0]:.2f}, {ci[1]:.2f}], same {same:.2f}%; '
                      f'cross - same {cross-same:+.2f} pp [95% CI {diff[0]:+.2f}, {diff[1]:+.2f}]; '
                      f'{"PASS" if gate else "FAIL"}')
                worst = min(detail, key=lambda row: row[-3])
                print(f'  weakest pair: {worst[2]} {worst[3]} {worst[4]}.{worst[5]} '
                      f'(cross first/second score ratio {float(worst[6]):.5g})')
                for leaf, folio, loc, addr, x, y, delta, w, s in detail:
                    out.writerow([name, lang, leaf, folio, loc, addr, x, y,
                                  f'{math.log(delta):.9f}', w, s])
    print('Frozen prediction:', 'PASS' if all(passed) else 'FAIL')


if __name__ == '__main__':
    main()
