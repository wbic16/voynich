#!/usr/bin/env python3
"""Lumora Round 2 — terminal landing, distance 1, into line 2.

Tests whether a block's line 1 final token lands as the initial token of
line 2 (the immediately next line), above a within-page line-order shuffle
control. Controls: target line 3, and the middle-token control at line 2.

Python 3 stdlib only. Usage:
    python3 search.py [ZL3b-n.txt] [IT2a-n.txt]
Defaults to both editions in the current directory.
"""
import random
import re
import statistics
import sys

SEED = 4401
SHUFFLES = 500

LINE_RE = re.compile(r"^<([^.>/]+)\.(\d+),([^>]+)>\s*(.*)$")
COMMENT_RE = re.compile(r"<![^>]*>")
BRACKET_RE = re.compile(r"\[([^:\]]+)(?::[^\]]*)?\]")

def tokenize(text):
    text = COMMENT_RE.sub(" ", text)
    text = text.replace("<%>", " ").replace("<$>", " ")
    text = BRACKET_RE.sub(r"\1", text)          # [a:b] -> a (first reading)
    text = text.replace("{", " ").replace("}", " ")
    text = text.replace("?", "").replace("'", "")
    toks = [t for t in re.split(r"[.,\s]+", text) if t]
    return toks

def parse(path):
    """Return list of pages; each page is a list of (block_id, block_index, tokens)
    for paragraph (type P) lines only, in file order."""
    pages = {}
    order = []
    block_counter = 0
    open_block = None  # block_id of the currently open P block on this page
    current_page = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = LINE_RE.match(raw.rstrip("\n"))
            if not m:
                continue
            folio, _num, code, text = m.groups()
            if folio != current_page:
                current_page = folio
                open_block = None
                if folio not in pages:
                    pages[folio] = []
                    order.append(folio)
            if len(code) < 2:
                continue
            marker, btype = code[0], code[1]
            if btype != "P":
                continue  # non-paragraph units excluded; they do not join blocks
            toks = tokenize(text)
            if marker in "@*":
                block_counter += 1
                open_block = block_counter
                idx = 1
                block_len = {}
                pages[folio].append([open_block, idx, toks])
            elif marker in "+=":
                if open_block is None:
                    continue
                prev = [e for e in pages[folio] if e[0] == open_block]
                idx = prev[-1][1] + 1 if prev else 1
                pages[folio].append([open_block, idx, toks])
                if marker == "=":
                    open_block = None
            # other markers ignored
    return [pages[f] for f in order]

def rate_for_sequence(seq, target, mode):
    """seq: list of (block_id, block_index, tokens). Adjacent pairs where the
    second line's block_index == target. mode: 'final' or 'middle' token of
    the first line vs initial token of the second."""
    hits = pairs = 0
    for a, b in zip(seq, seq[1:]):
        if b[1] != target or not a[2] or not b[2]:
            continue
        pairs += 1
        src = a[2][-1] if mode == "final" else a[2][len(a[2]) // 2]
        if src == b[2][0]:
            hits += 1
    return hits, pairs

def observed_pairs(pages, target):
    """Distance-1 pairs taken from true block structure: consecutive lines
    inside one block, second line at block_index == target."""
    hits_f = hits_m = pairs = 0
    for page in pages:
        blocks = {}
        for entry in page:
            blocks.setdefault(entry[0], []).append(entry)
        for lines in blocks.values():
            lines.sort(key=lambda e: e[1])
            for a, b in zip(lines, lines[1:]):
                if b[1] != target or not a[2] or not b[2]:
                    continue
                pairs += 1
                if a[2][-1] == b[2][0]:
                    hits_f += 1
                if a[2][len(a[2]) // 2] == b[2][0]:
                    hits_m += 1
    return hits_f, hits_m, pairs

def run(path):
    pages = parse(path)
    n_lines = sum(len(p) for p in pages)
    print(f"== {path}: {len(pages)} pages, {n_lines} paragraph lines ==")
    rng = random.Random(SEED)
    for target, mode, label in [
        (2, "final", "MAIN  final-token -> line 2 initial"),
        (3, "final", "CTRL-A final-token -> line 3 initial"),
        (2, "middle", "CTRL-B middle-token -> line 2 initial"),
    ]:
        hf, hm, pairs = observed_pairs(pages, target)
        hits = hf if mode == "final" else hm
        obs = hits / pairs if pairs else 0.0
        rates = []
        for _ in range(SHUFFLES):
            th = tp = 0
            for page in pages:
                seq = page[:]
                rng.shuffle(seq)
                h, p = rate_for_sequence(seq, target, mode)
                th += h
                tp += p
            rates.append(th / tp if tp else 0.0)
        mean = statistics.mean(rates)
        sd = statistics.pstdev(rates)
        z = (obs - mean) / sd if sd else 0.0
        frac = sum(1 for r in rates if r >= obs) / len(rates)
        rel = (obs - mean) / mean * 100 if mean else 0.0
        print(f"{label}: pairs={pairs} hits={hits} observed={obs:.4f} "
              f"shuffle_mean={mean:.4f} sd={sd:.4f} excess={rel:+.2f}% "
              f"z={z:+.2f} frac_shuffles_ge_obs={frac:.3f}")
    print()

if __name__ == "__main__":
    files = sys.argv[1:] or ["ZL3b-n.txt", "IT2a-n.txt"]
    for f in files:
        run(f)
