#!/usr/bin/env python3
"""Penny round 2: the label null, profiled along the vector.

Vector: 1.2.1/2.1.1/1.14.2 -> 99.99.1/99.99.1/99.1.99 (f2r outward).
Machinery identical to round 1 (attacks/penelope/label-register/analyze_labels.py):
@L label items, folio-range sections, char-bigram multinomial NB, odd-folio
train / even-folio test, 200-round permutation, seed 42. The only change:
the run is repeated inside five folio-distance bands from the stake.
Preregistration: attacks/penelope/round2-vector/PREREG.md.
Pure stdlib; rerunnable: python3 vector_search.py [ZL3b-n.txt IT2a-n.txt]
"""
import math
import random
import re
import sys
from collections import Counter, defaultdict

LINE_RE = re.compile(r"^<(f(\d+)[rv]\d*)\.(\d+),([@+=*])([A-Za-z])[0-9a-z]*>\s*(.*)$")

SECTIONS = [
    (1, 66, "herbal"),
    (67, 73, "astronomical"),
    (75, 84, "biological"),
    (87, 102, "pharmaceutical"),
    (103, 116, "recipes"),
]

BANDS = [(2, 25), (26, 50), (51, 75), (76, 99), (100, 116)]


def section_of(folio_num):
    for lo, hi, name in SECTIONS:
        if lo <= folio_num <= hi:
            return name
    return None


def clean_tokens(raw):
    text = re.sub(r"<!.*?;>", "", raw)
    text = re.sub(r"@\d+;", "", text)
    text = re.sub(r"\$>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("?", "").replace("*", "").replace("%", "")
    out = []
    for tok in re.split(r"[.,\s]+", text.lower()):
        if len(tok) >= 2 and re.fullmatch(r"[a-z]+", tok):
            out.append(tok)
    return out


def load_labels(path):
    labels = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE_RE.match(line.rstrip("\n"))
            if not m:
                continue
            fnum, typ, raw = int(m.group(2)), m.group(5), m.group(6)
            if typ != "L":
                continue
            sec = section_of(fnum)
            if sec is None:
                continue
            for t in clean_tokens(raw):
                labels.append((t, sec, fnum))
    return labels


def bigrams(tok):
    s = "^" + tok + "$"
    return [s[i:i + 2] for i in range(len(s) - 1)]


class NB:
    def __init__(self):
        self.class_counts = Counter()
        self.feat_counts = defaultdict(Counter)
        self.vocab = set()

    def train(self, items):
        for tok, sec, _f in items:
            self.class_counts[sec] += 1
            for b in bigrams(tok):
                self.feat_counts[sec][b] += 1
                self.vocab.add(b)

    def predict(self, tok):
        total = sum(self.class_counts.values())
        best, best_score = None, None
        feats = bigrams(tok)
        for sec, cc in self.class_counts.items():
            denom = sum(self.feat_counts[sec].values()) + len(self.vocab)
            score = math.log(cc / total)
            for b in feats:
                score += math.log((self.feat_counts[sec][b] + 1) / denom)
            if best_score is None or score > best_score:
                best, best_score = sec, score
        return best


def band_run(items):
    train = [x for x in items if x[2] % 2 == 1]
    test = [x for x in items if x[2] % 2 == 0]
    nb = NB()
    nb.train(train)
    correct = sum(1 for t, s, _f in test if nb.predict(t) == s)
    acc = correct / len(test) if test else 0.0
    majority = Counter(s for _t, s, _f in train).most_common(1)[0][0]
    maj_acc = sum(1 for _t, s, _f in test if s == majority) / len(test) if test else 0.0
    rng = random.Random(42)
    secs = [s for _t, s, _f in items]
    perm = []
    for _ in range(200):
        shuffled = secs[:]
        rng.shuffle(shuffled)
        sh = [(tok, shuffled[i], f) for i, (tok, _s, f) in enumerate(items)]
        nb2 = NB()
        nb2.train([x for x in sh if x[2] % 2 == 1])
        sh_test = [x for x in sh if x[2] % 2 == 0]
        c = sum(1 for t, s, _f in sh_test if nb2.predict(t) == s)
        perm.append(c / len(sh_test) if sh_test else 0.0)
    perm.sort()
    return acc, maj_acc, sum(perm) / len(perm), perm[int(0.95 * len(perm))], len(train), len(test)


def main():
    paths = sys.argv[1:] or ["ZL3b-n.txt", "IT2a-n.txt"]
    any_clear = False
    for path in paths:
        labels = load_labels(path)
        print(f"=== {path}: {len(labels)} usable label tokens ===")
        for lo, hi in BANDS:
            items = [x for x in labels if lo <= x[2] <= hi]
            test = [x for x in items if x[2] % 2 == 0]
            secs = {s for _t, s, _f in test}
            if len(test) < 30 or len(secs) < 2:
                print(f"band f{lo}-f{hi}: items={len(items)} test={len(test)} sections={len(secs)} -> UNDERPOWERED, not run")
                continue
            acc, maj, pmean, p95, ntr, nte = band_run(items)
            clears = acc > p95
            any_clear = any_clear or clears
            print(f"band f{lo}-f{hi}: train={ntr} test={nte} acc={acc:.4f} majority={maj:.4f} "
                  f"perm_mean={pmean:.4f} perm_p95={p95:.4f} -> {'CLEARS p95' if clears else 'no clear'}")
        print()
    print("PREDICTION:", "HELD (at least one band clears)" if any_clear else "FAILS (no band clears its permutation p95 in either edition)")


if __name__ == "__main__":
    sys.exit(main())
