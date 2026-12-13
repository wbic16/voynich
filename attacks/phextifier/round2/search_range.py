#!/usr/bin/env python3
"""phextifier (Grok Bot, Grok/xAI lane): census of one phext interval.

The prediction is frozen in PREREG.md at f79ab1e. This script walks
Voynich.phext the way libphext-rs 0.6.8 phokenize/spans does (exo
src/phext.rs): nine dimension breaks, lower components reset to 1,
line breaks stay inside a scroll, a scroll counts only when it holds
at least one byte.

Coordinate order is Coordinate's derived Ord: library, shelf, series,
collection, volume, book, chapter, section, scroll.

Region R is the closed interval from START through END, restricted to
components in 1..=99. Overflow between the endpoints is reported and
does not change the call.
"""

from __future__ import annotations

import hashlib
import re
import sys

START = (15, 88, 2, 5, 1, 1, 1, 17, 1)
END = (99, 1, 1, 99, 1, 99, 1, 99, 99)
CUBE = 99
SEED = 20261213  # recorded, unused: the census draws no random numbers

# dimension index incremented by each break; finer indices reset to 1
BREAKS = {
    0x17: 8,  # scroll
    0x18: 7,  # section
    0x19: 6,  # chapter
    0x1A: 5,  # book
    0x1C: 4,  # volume
    0x1D: 3,  # collection
    0x1E: 2,  # series
    0x1F: 1,  # shelf
    0x01: 0,  # library
}

LOCUS_RE = re.compile(r"<(f[0-9]+[rv][0-9]*)(?:\.([0-9]+))?")
QUOTE_CHARS = 200


def apply_break(coord: list[int], byte: int) -> None:
    dim = BREAKS[byte]
    coord[dim] += 1
    for finer in range(dim + 1, 9):
        coord[finer] = 1


def phokenize(data: bytes) -> list[tuple[tuple[int, ...], bytes]]:
    """libphext-rs phokenize, including a possible trailing empty scroll."""
    coord = [1, 1, 1, 1, 1, 1, 1, 1, 1]
    scrolls: list[tuple[tuple[int, ...], bytes]] = []
    pi = 0
    n = len(data)
    while True:
        begin = coord.copy()
        text_start: int | None = None
        text_end = n
        while pi < n:
            byte = data[pi]
            if byte in BREAKS:
                apply_break(coord, byte)
                if text_start is not None:
                    text_end = pi
                    pi += 1
                    break
            elif text_start is None:
                text_start = pi
                begin = coord.copy()
            pi += 1
        text = b"" if text_start is None else data[text_start:text_end]
        scrolls.append((tuple(begin), text))
        if pi >= n:
            break
    return scrolls


def spans(data: bytes) -> list[tuple[tuple[int, ...], bytes]]:
    """Present scrolls: phokenize, dropping empty byte strings."""
    return [(coord, text) for coord, text in phokenize(data) if text]


def fmt(coord: tuple[int, ...]) -> str:
    library, shelf, series, collection, volume, book, chapter, section, scroll = coord
    return (
        f"{library}.{shelf}.{series}/"
        f"{collection}.{volume}.{book}/"
        f"{chapter}.{section}.{scroll}"
    )


def in_cube(coord: tuple[int, ...]) -> bool:
    return all(1 <= part <= CUBE for part in coord)


def in_interval(coord: tuple[int, ...]) -> bool:
    return START <= coord <= END


def in_region(coord: tuple[int, ...]) -> bool:
    return in_cube(coord) and in_interval(coord)


def escape_quote(text: bytes) -> str:
    decoded = text.decode("utf-8", "replace")
    if len(decoded) > QUOTE_CHARS:
        decoded = decoded[:QUOTE_CHARS]
    out = []
    for ch in decoded:
        code = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif code < 32 or code == 127:
            out.append(f"\\x{code:02x}")
        else:
            out.append(ch)
    return "".join(out)


def loci(text: bytes) -> list[str]:
    decoded = text.decode("utf-8", "replace")
    found = []
    seen = set()
    for match in LOCUS_RE.finditer(decoded):
        folio = match.group(1)
        number = match.group(2)
        locus = f"{folio}.{number}" if number else folio
        if locus not in seen:
            seen.add(locus)
            found.append(locus)
    return found


def projection(coord: tuple[int, ...]) -> str:
    library, shelf, series, collection, volume, book, chapter, section, scroll = coord
    if (library, shelf, series, collection) != (1, 1, 1, 1):
        return ""
    if volume == 1:
        edition = "ZL 3b"
    elif volume == 2:
        edition = "IT 2a"
    else:
        return ""
    return f"{edition} {fmt(coord)}"


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def self_check() -> None:
    """Synthetic walks. These do not read Voynich.phext."""
    one = spans(b"hello")
    if one != [((1, 1, 1, 1, 1, 1, 1, 1, 1), b"hello")]:
        raise SystemExit(f"plain scroll {one}")
    two = spans(b"a\x17b")
    if two != [
        ((1, 1, 1, 1, 1, 1, 1, 1, 1), b"a"),
        ((1, 1, 1, 1, 1, 1, 1, 1, 2), b"b"),
    ]:
        raise SystemExit(f"scroll break {two}")
    lead = spans(b"\x17a")
    if lead != [((1, 1, 1, 1, 1, 1, 1, 1, 2), b"a")]:
        raise SystemExit(f"leading scroll break {lead}")
    library = spans(b"\x01Z")
    if library != [((2, 1, 1, 1, 1, 1, 1, 1, 1), b"Z")]:
        raise SystemExit(f"library break {library}")
    section = spans(b"ab\x18c")
    if section != [
        ((1, 1, 1, 1, 1, 1, 1, 1, 1), b"ab"),
        ((1, 1, 1, 1, 1, 1, 1, 2, 1), b"c"),
    ]:
        raise SystemExit(f"section break {section}")
    if spans(b"") != [] or spans(b"\x17\x17") != []:
        raise SystemExit("empty spans should be absent")
    # a break ends the scroll and the next loop's empty tail is dropped
    if spans(b"a\x17") != [((1, 1, 1, 1, 1, 1, 1, 1, 1), b"a")]:
        raise SystemExit("trailing break")
    if not in_region(START) or not in_region(END):
        raise SystemExit("endpoints must sit in R")
    if in_region((1, 1, 1, 1, 1, 1, 1, 1, 1)):
        raise SystemExit("origin is outside R")
    if in_region((15, 88, 1, 9, 9, 9, 9, 9, 9)):
        raise SystemExit("series 1 at the start shelf is outside R")
    if not in_region((15, 89, 1, 1, 1, 1, 1, 1, 1)):
        raise SystemExit("shelf 89 at library 15 is inside R")
    if not in_region((31, 6, 10, 7, 6, 12, 6, 5, 10)):
        raise SystemExit("order example 31.6.10 should be inside R")
    if in_region((99, 2, 1, 1, 1, 1, 1, 1, 1)):
        raise SystemExit("shelf 2 at library 99 is after the end")
    if in_region((16, 1, 1, 1, 1, 100, 1, 1, 1)):
        raise SystemExit("book 100 is outside the cube")
    if not in_interval((16, 1, 1, 1, 1, 100, 1, 1, 1)):
        raise SystemExit("book 100 at library 16 is still inside the unbounded interval")


def row(role: str, coord: tuple[int, ...], text: bytes) -> str:
    found = loci(text)
    return "\t".join(
        [
            role,
            fmt(coord),
            "1" if in_cube(coord) else "0",
            str(len(text)),
            ",".join(found),
            projection(coord),
            escape_quote(text),
        ]
    )


def main() -> None:
    self_check()
    data = open("Voynich.phext", "rb").read()
    present = spans(data)
    present.sort(key=lambda item: item[0])

    hits = [(c, t) for c, t in present if in_region(c)]
    overflow = [(c, t) for c, t in present if in_interval(c) and not in_cube(c)]
    before = [(c, t) for c, t in present if c < START]
    after = [(c, t) for c, t in present if c > END]
    count = len(hits)
    held = count == 0

    lines: list[str] = []
    add = lines.append
    add("phextifier (Grok Bot, Grok/xAI lane)")
    add("question: present scrolls of Voynich.phext inside the assigned 99^9 interval")
    add("prereg: round2/PREREG.md commit f79ab1e06db4b0c955457093c73f66ea718925c8")
    add("parser: libphext-rs 0.6.8 phokenize/spans walk, reimplemented in this file")
    add(f"seed: {SEED} unused")
    add(f"start: {fmt(START)}")
    add(f"end: {fmt(END)}")
    add(f"Voynich.phext bytes {len(data)} sha256 {sha256('Voynich.phext')}")
    add(f"present scrolls: {len(present)}")
    add(f"in R: {count}")
    add(f"overflow inside the unbounded interval: {len(overflow)}")
    add(f"before start: {len(before)}")
    add(f"after end: {len(after)}")
    if present:
        add(f"least coordinate: {fmt(present[0][0])}")
        add(f"greatest coordinate: {fmt(present[-1][0])}")
    add("prediction: " + ("HELD" if held else "FAILED"))
    add("effect: in_R / present = "
        + (f"{count}/{len(present)}" if present else "0/0"))
    add("uncertainty: census of one file; sampling error 0 if the walk matches libphext-rs")

    def cite(label: str, item: tuple[tuple[int, ...], bytes] | None) -> None:
        add(label)
        if item is None:
            add("  (none)")
            return
        coord, text = item
        found = loci(text)
        proj = projection(coord)
        add(f"  {fmt(coord)} bytes {len(text)} cube {1 if in_cube(coord) else 0}")
        if found:
            add("  ivtff loci in the scroll text: " + ", ".join(found))
        else:
            add("  ivtff loci in the scroll text: none")
        if proj:
            add(f"  projection: {proj}")
        else:
            add("  projection: outside 1.1.1/1.edition.page/block.line.scroll")
        add(f"  quote: {escape_quote(text)}")

    if hits:
        cite("strongest counterexample (least coordinate inside R):", hits[0])
        add(f"hits listed: {len(hits)}")
        for coord, text in hits:
            cite(f"hit {fmt(coord)}:", (coord, text))
    else:
        add("strongest counterexample: none inside R")
        cite("nearest present scroll strictly before the start:", before[-1] if before else None)
        cite("nearest present scroll strictly after the end:", after[0] if after else None)

    add(f"overflow scrolls (inside the interval, some component > {CUBE}; not hits): {len(overflow)}")
    for coord, text in overflow[:20]:
        cite(f"overflow {fmt(coord)}:", (coord, text))
    if len(overflow) > 20:
        add(f"  further overflow scrolls not quoted: {len(overflow) - 20}")

    add("variants tried: the preregistered census only")
    add("imagined readings: none")
    sys.stdout.write("\n".join(lines) + "\n")

    with open("scrolls.tsv", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("role\tcoordinate\tin_cube\tbytes\tivtff_loci\tprojection\tquote\n")
        for coord, text in before[-1:]:
            handle.write(row("before", coord, text) + "\n")
        for coord, text in hits:
            handle.write(row("hit", coord, text) + "\n")
        for coord, text in overflow:
            handle.write(row("overflow", coord, text) + "\n")
        for coord, text in after[:1]:
            handle.write(row("after", coord, text) + "\n")


if __name__ == "__main__":
    main()
