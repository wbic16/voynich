#!/usr/bin/env python3
"""Emi Prime's round 3 slice: map f11v, f12r, f12v to native coordinates.

Frame decisions in FRAME.md. Reads ZL3b-n.txt and IT2a-n.txt from the
current directory (repository root) and prints the mapping table.
Pure Python 3, no dependencies.
"""
import re
from pathlib import Path

SIDES = ['f11v', 'f12r', 'f12v']
REC = re.compile(r'<(f\w+)\.(\d+),([@+*=])([A-Za-z])(\w*)>\s*(.*)')
HDR = re.compile(r'<(f\w+)>\s*<!\s*(.*?)>')

def load(file):
    headers, records = {}, {}
    for line in Path(file).read_text().splitlines():
        h = HDR.match(line)
        if h:
            headers[h.group(1)] = h.group(2).strip()
            continue
        m = REC.match(line)
        if m:
            page, num, mark, kind, sub, text = m.groups()
            records.setdefault(page, []).append(
                {'num': int(num), 'mark': mark, 'kind': kind,
                 'code': kind + sub, 'text': text})
    return headers, records

def header_vars(h):
    out = {}
    for part in h.split():
        if part.startswith('$') and '=' in part:
            k, v = part[1:].split('=', 1)
            out[k] = v
    return out

def blocks(recs):
    """Yield (block_no, line_no, record) under the FRAME rules."""
    out = []
    b = 0
    ln = 0
    prev = None
    for r in recs:
        start = (prev is None or r['mark'] in '@*=' or '<%>' in r['text']
                 or '<$>' in prev['text'] or prev['kind'] != 'P')
        if start:
            b += 1
            ln = 0
        ln += 1
        out.append((b, ln, r))
        prev = r
    return out

def side_table(side, headers, records):
    lines = [f"## {side}", ""]
    if side not in headers:
        lines.append("No page header and no records in this edition. "
                     "The side has no loci to map.")
        lines.append("")
        return lines, []
    hv = header_vars(headers[side])
    lines.append(f"Header: `<! {headers[side]}>` — Quire {hv.get('Q')}, "
                 f"Section {hv.get('I')}, Language {hv.get('L')}, Hand {hv.get('H')}")
    lines.append("")
    lines.append("| Locus | Code | Native coordinate |")
    lines.append("|---|---|---|")
    folio = re.search(r'\d+', side).group()
    sid = side[-1]
    prefix = f"{hv.get('Q')}.{folio}.{sid}/{hv.get('I')}.{hv.get('L')}.{hv.get('H')}"
    rows = []
    for b, ln, r in blocks(records.get(side, [])):
        coord = f"{prefix}/{b}.{ln}.{r['kind']}"
        rows.append((f"{side}.{r['num']}", coord))
        lines.append(f"| {side}.{r['num']} | {r['mark']}{r['code']} | {coord} |")
    lines.append("")
    return lines, rows

if __name__ == '__main__':
    for name, file in [('ZL 3b', 'ZL3b-n.txt'), ('IT 2a', 'IT2a-n.txt')]:
        headers, records = load(file)
        print(f"# {name}")
        print()
        for side in SIDES:
            ls, _ = side_table(side, headers, records)
            print('\n'.join(ls))
