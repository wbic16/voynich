#!/usr/bin/env python3
"""Penelope's Voynich attack: do label tokens form a distinct register?

Prediction (blind note, EE 4332): a label token's character profile predicts
its manuscript section better than chance AND better than body-text tokens
from the same folios predict theirs.

Method: multinomial naive Bayes over character bigrams (with boundary
markers), train on odd folios, test on even folios. Controls: majority-class
baseline, label permutation (seed 42, 200 rounds), body-token control run
through the identical procedure. Pure stdlib; rerunnable.

Editions: ZL 3b (Edition 1) primary, IT 2a (Edition 2) rerun.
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


def section_of(folio_num):
    for lo, hi, name in SECTIONS:
        if lo <= folio_num <= hi:
            return name
    return None  # 74 (missing), 85-86 (foldout), anything else: excluded, counted


def clean_tokens(raw):
    """EVA line text -> tokens, with declared cleaning rules."""
    text = re.sub(r"<!.*?;>", "", raw)          # transcriber comments
    text = re.sub(r"@\d+;", "", text)           # symbol codes
    text = re.sub(r"\$>", "", text)             # end markers
    # bracketed alternates [a:b] -> first reading
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("?", "").replace("*", "").replace("%", "")
    out = []
    for tok in re.split(r"[.,\s]+", text.lower()):
        if len(tok) >= 2 and re.fullmatch(r"[a-z]+", tok):
            out.append(tok)
    return out


def load(path):
    """Return (label_items, body_items, excluded_label_lines, unassigned)."""
    labels, body = [], []
    excluded_lines = 0
    unassigned = 0
    label_folios = set()
    parsed = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE_RE.match(line.rstrip("\n"))
            if not m:
                continue
            folio, fnum, _ln, _mark, typ, raw = (
                m.group(1), int(m.group(2)), m.group(3), m.group(4), m.group(5), m.group(6))
            parsed.append((folio, fnum, typ, raw))
            if typ == "L":
                label_folios.add(folio)
    for folio, fnum, typ, raw in parsed:
        sec = section_of(fnum)
        toks = clean_tokens(raw)
        if typ == "L":
            if sec is None:
                unassigned += len(toks)
                continue
            if not toks:
                excluded_lines += 1
                continue
            for t in toks:
                labels.append((t, sec, fnum))
        elif typ == "P" and folio in label_folios and sec is not None:
            for t in toks:
                body.append((t, sec, fnum))
    return labels, body, excluded_lines, unassigned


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


def run(items, label):
    train = [x for x in items if x[2] % 2 == 1]
    test = [x for x in items if x[2] % 2 == 0]
    nb = NB()
    nb.train(train)
    correct = sum(1 for t, s, _f in test if nb.predict(t) == s)
    acc = correct / len(test) if test else 0.0
    majority = Counter(s for _t, s, _f in train).most_common(1)[0][0]
    maj_acc = sum(1 for _t, s, _f in test if s == majority) / len(test) if test else 0.0
    # confusion: most common (true -> predicted) errors
    conf = Counter()
    for t, s, _f in test:
        p = nb.predict(t)
        if p != s:
            conf[(s, p)] += 1
    # permutation control on the label set only
    perm_accs = []
    if label == "labels":
        rng = random.Random(42)
        secs = [s for _t, s, _f in items]
        for _ in range(200):
            shuffled = secs[:]
            rng.shuffle(shuffled)
            sh_items = [(tok, shuffled[i], f) for i, (tok, _s, f) in enumerate(items)]
            sh_train = [x for x in sh_items if x[2] % 2 == 1]
            sh_test = [x for x in sh_items if x[2] % 2 == 0]
            nb2 = NB()
            nb2.train(sh_train)
            c = sum(1 for t, s, _f in sh_test if nb2.predict(t) == s)
            perm_accs.append(c / len(sh_test) if sh_test else 0.0)
    print(f"[{label}] items={len(items)} train={len(train)} test={len(test)}")
    print(f"[{label}] accuracy={acc:.4f} ({correct}/{len(test)})  majority-baseline={maj_acc:.4f}")
    if perm_accs:
        perm_accs.sort()
        print(f"[{label}] permutation mean={sum(perm_accs)/len(perm_accs):.4f} "
              f"p95={perm_accs[int(0.95 * len(perm_accs))]:.4f} max={perm_accs[-1]:.4f}")
    if conf:
        top = ", ".join(f"{a}->{b} x{n}" for (a, b), n in conf.most_common(3))
        print(f"[{label}] top confusions: {top}")
    return acc, maj_acc


def main():
    import os
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
    for name, ed in (("ZL3b-n.txt", 1), ("IT2a-n.txt", 2)):
        path = os.path.join(root, name)
        print(f"=== Edition {ed}: {path} ===")
        labels, body, excl, unas = load(path)
        print(f"label tokens usable={len(labels)}  body tokens (same folios)={len(body)}  "
              f"label lines with no usable token={excl}  label tokens on unassigned folios={unas}")
        print(f"label sections: {dict(Counter(s for _t, s, _f in labels))}")
        run(labels, "labels")
        run(body, "body")
        print()


if __name__ == "__main__":
    sys.exit(main())
