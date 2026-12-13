#!/usr/bin/env python3
"""Lumora — terminal landings.

Test (preregistered in BLIND-NOTE.md): on a given page, a line's FINAL token
recurs as the INITIAL token of a later line on the same page more often than
under within-page line-order shuffles. A line's MIDDLE token is run through
the identical statistic as a within-data control.

Input: IVTFF transliteration files (ZL3b-n.txt, IT2a-n.txt) from the repo root.
Python 3 standard library only. Seed fixed: 4331. Shuffles: 500 per edition.
"""
import random
import re
import statistics
import sys

SEED = 4331
SHUFFLES = 500

LINE_RE = re.compile(r"^<(f[^.>]+)\.(\d+),[^>]*>\s*(.*)$")
INLINE_TAG_RE = re.compile(r"<[^>]*>")
BRACKET_RE = re.compile(r"\[([^\]:]*)(?::[^\]]*)?\]")


def tokenize(text):
    text = INLINE_TAG_RE.sub("", text)
    text = BRACKET_RE.sub(r"\1", text)
    text = text.replace("<%>", " ").replace("<$>", " ")
    parts = re.split(r"[.,\s]+", text)
    tokens = []
    for p in parts:
        p = p.strip(" \t\r\n-")
        if p:
            tokens.append(p)
    return tokens


def parse(path):
    pages = {}  # page id -> list of token lists, in file order
    order = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = LINE_RE.match(raw.rstrip("\n"))
            if not m:
                continue
            page, _lineno, text = m.groups()
            toks = tokenize(text)
            if not toks:
                continue
            if page not in pages:
                pages[page] = []
                order.append(page)
            pages[page].append(toks)
    return [pages[p] for p in order]


def rate(lines, pick):
    """Fraction of lines (excluding the page's last) whose picked token
    recurs as the initial token of a later line on the same page."""
    hits = 0
    eligible = 0
    for i, line in enumerate(lines[:-1]):
        eligible += 1
        cand = pick(line)
        if any(later[0] == cand for later in lines[i + 1:]):
            hits += 1
    return hits, eligible


def page_stat(pages, pick):
    hits = sum(rate(lines, pick)[0] for lines in pages)
    elig = sum(rate(lines, pick)[1] for lines in pages)
    return hits, elig, (hits / elig if elig else 0.0)


def shuffled_pages(pages, rng):
    out = []
    for lines in pages:
        cp = list(lines)
        rng.shuffle(cp)
        out.append(cp)
    return out


def run(path):
    pages = parse(path)
    n_lines = sum(len(p) for p in pages)
    picks = {
        "final": lambda toks: toks[-1],
        "middle": lambda toks: toks[len(toks) // 2],
    }
    print(f"file={path} pages={len(pages)} lines={n_lines}")
    for name, pick in picks.items():
        hits, elig, obs = page_stat(pages, pick)
        rng = random.Random(SEED)
        sims = []
        for _ in range(SHUFFLES):
            _, _, r = page_stat(shuffled_pages(pages, rng), pick)
            sims.append(r)
        mean = statistics.fmean(sims)
        sd = statistics.pstdev(sims)
        z = (obs - mean) / sd if sd > 0 else 0.0
        pct = sum(1 for s in sims if s >= obs) / len(sims)
        excess = obs - mean
        rel = (excess / mean * 100.0) if mean else 0.0
        print(
            f"  {name}: hits={hits} eligible={elig} observed={obs:.4f} "
            f"shuffle_mean={mean:.4f} shuffle_sd={sd:.4f} excess={excess:+.4f} "
            f"relative_excess={rel:+.2f}% z={z:+.2f} shuffle_frac_ge_observed={pct:.3f}"
        )


if __name__ == "__main__":
    files = sys.argv[1:] or ["ZL3b-n.txt", "IT2a-n.txt"]
    for f in files:
        run(f)
