#!/usr/bin/env python3
"""Map f4r, f4v, and f5r into voynich-native coordinates.

The frame is the one frozen in PREDICTION.md, the same block rule as
attacks/shelly/round2-vector/vector_search.py. This script does not edit
that folder. It writes map-ZL.tsv, map-IT.tsv, disagreements.tsv, and
resistant.tsv next to itself.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SIDES = ("f4r", "f4v", "f5r")
EDITIONS = (
    ("ZL", "Zandbergen–Landini 3b", "ZL3b-n.txt"),
    ("IT", "Takahashi 2a", "IT2a-n.txt"),
)

HEAD_RE = re.compile(r"<(f\w+)>\s*<!\s*(.*)>")
VAR_RE = re.compile(r"\$([A-Z])=([^\s>]+)")
LOCUS_RE = re.compile(r"^<((f\w+))\.([^,>]+),([^>]+)>")
SECTION = {"T": 1, "H": 2, "A": 3, "B": 4, "P": 5, "C": 6, "S": 7, "Z": 8}


def kind_of(type_code: str) -> int:
    if type_code == "P0":
        return 1
    if type_code.startswith("L"):
        return 2
    if type_code.startswith("P"):
        return 3
    if type_code.startswith("C"):
        return 4
    if type_code.startswith("R"):
        return 5
    return 6


def page_axes(page: str, variables: dict) -> tuple[int, int, int, int, int, int]:
    quire_letter = variables.get("Q", "")
    quire = ord(quire_letter) - ord("A") + 1 if len(quire_letter) == 1 and quire_letter.isalpha() else 0
    folio_match = re.match(r"f(\d+)", page)
    folio = int(folio_match.group(1)) if folio_match else 0
    side_match = re.match(r"f\d+([rv])", page)
    side = {"r": 1, "v": 2}.get(side_match.group(1) if side_match else "", 0)
    section = SECTION.get(variables.get("I", ""), 0)
    language = {"A": 1, "B": 2}.get(variables.get("L"), 0)
    hand_raw = variables.get("H", "")
    hand = int(hand_raw) if hand_raw.isdigit() else 0
    return quire, folio, side, section, language, hand


def fmt_coord(quire, folio, side, section, language, hand, block, line, kind) -> str:
    return f"{quire}.{folio}.{side}/{section}.{language}.{hand}/{block}.{line}.{kind}"


def load_edition(filename: str):
    headers = {}
    duplicates = []
    by_page = {page: [] for page in SIDES}
    for line in (ROOT / filename).read_text().splitlines():
        header = HEAD_RE.match(line)
        if header:
            page, body = header.groups()
            if page not in SIDES:
                continue
            if page in headers:
                duplicates.append(page)
                continue
            headers[page] = dict(VAR_RE.findall(body))
            continue
        match = LOCUS_RE.match(line)
        if not match:
            continue
        _full, page, number, code = match.groups()
        if page not in SIDES:
            continue
        by_page[page].append(
            {
                "page": page,
                "number": number,
                "code": code,
                "mark": code[:1],
                "type": code[1:],
                "text": line.split(">", 1)[1],
                "locus": f"{page}.{number},{code}",
            }
        )
    rows = []
    for page in SIDES:
        variables = headers.get(page, {})
        base = page_axes(page, variables)
        block = 0
        line_index = 0
        previous_closed = True
        for locus in by_page[page]:
            opens = previous_closed or locus["mark"] != "+" or "<%>" in locus["text"]
            signals = []
            if previous_closed:
                signals.append("previous <$> or page start")
            if locus["mark"] != "+":
                signals.append(f"mark {locus['mark']}")
            if "<%>" in locus["text"]:
                signals.append("<%>")
            if opens:
                block += 1
                line_index = 1
            else:
                line_index += 1
            kind = kind_of(locus["type"])
            quire, folio, side, section, language, hand = base
            locus.update(
                {
                    "block": block,
                    "line": line_index,
                    "kind": kind,
                    "opens": opens,
                    "signals": signals,
                    "variables": variables,
                    "quire": quire,
                    "folio": folio,
                    "side": side,
                    "section": section,
                    "language": language,
                    "hand": hand,
                    "coordinate": fmt_coord(
                        quire, folio, side, section, language, hand, block, line_index, kind
                    ),
                }
            )
            rows.append(locus)
            previous_closed = "<$>" in locus["text"]
    return {"headers": headers, "duplicates": duplicates, "rows": rows}


def resistance(locus, header_present: bool) -> list[str]:
    """Reasons this locus resists the frame. Empty means it sits inside the rule."""
    reasons = []
    variables = locus["variables"]
    if not header_present:
        reasons.append("page header missing")
    for key in ("Q", "I", "L", "H"):
        if key not in variables:
            reasons.append(f"header ${key} missing")
    if variables.get("H") == "@":
        reasons.append("header hand is @")
    if locus["kind"] == 6:
        reasons.append(f"type {locus['type']} is outside the kind list")
    if locus["type"].startswith("L") and locus["block"] < 1:
        reasons.append("label with no block")
    # Ambiguous only when the continuation mark and the paragraph mark disagree
    # with the preceding close. Both firing, or a non-continuation mark, is the rule.
    has_open = "<%>" in locus["text"]
    continued = locus["mark"] == "+"
    closed_before = "previous <$> or page start" in locus["signals"]
    if continued and has_open and not closed_before:
        reasons.append("'+' continuation also carries <%> and the previous line is still open")
    if continued and not has_open and closed_before and locus["line"] == 1 and locus["block"] > 1:
        reasons.append("block opens on a '+' line only because the previous line closed")
    return reasons


def write_tsv(path: Path, rows, columns):
    lines = ["\t".join(columns)]
    for row in rows:
        lines.append("\t".join("" if row.get(column) is None else str(row[column]) for column in columns))
    path.write_text("\n".join(lines) + "\n")


def main():
    loaded = {}
    map_rows = {}
    resistant_rows = []
    for code, _label, filename in EDITIONS:
        edition = load_edition(filename)
        loaded[code] = edition
        rows = []
        for locus in edition["rows"]:
            variables = locus["variables"]
            rows.append(
                {
                    "page": locus["page"],
                    "locus_id": locus["locus"],
                    "kind": locus["kind"],
                    "coordinate": locus["coordinate"],
                    "Q": variables.get("Q", ""),
                    "I": variables.get("I", ""),
                    "L": variables.get("L", ""),
                    "H": variables.get("H", ""),
                    "block": locus["block"],
                    "line": locus["line"],
                    "mark": locus["mark"],
                    "type": locus["type"],
                }
            )
            for reason in resistance(locus, locus["page"] in edition["headers"]):
                resistant_rows.append(
                    {
                        "edition": code,
                        "page": locus["page"],
                        "locus_id": locus["locus"],
                        "reason": reason,
                    }
                )
        map_rows[code] = rows
        if edition["duplicates"]:
            raise SystemExit(f"{code}: duplicate headers {edition['duplicates']}")

    columns = ["page", "locus_id", "kind", "coordinate", "Q", "I", "L", "H", "block", "line", "mark", "type"]
    write_tsv(HERE / "map-ZL.tsv", map_rows["ZL"], columns)
    write_tsv(HERE / "map-IT.tsv", map_rows["IT"], columns)

    by_key = {}
    for code in ("ZL", "IT"):
        for row in map_rows[code]:
            page, number = row["locus_id"].split(".", 1)[0], row["locus_id"].split(".", 1)[1].split(",", 1)[0]
            by_key.setdefault((page, number), {})[code] = row

    disagreements = []
    for key in sorted(by_key, key=lambda item: (SIDES.index(item[0]), int(item[1]) if item[1].isdigit() else item[1])):
        page, number = key
        pair = by_key[key]
        if "ZL" not in pair or "IT" not in pair:
            present = "ZL" if "ZL" in pair else "IT"
            missing = "IT" if present == "ZL" else "ZL"
            disagreements.append(
                {
                    "page": page,
                    "locus_number": number,
                    "field": "existence",
                    "ZL": pair.get("ZL", {}).get("locus_id", ""),
                    "IT": pair.get("IT", {}).get("locus_id", ""),
                    "reason": f"locus {number} on {page} is absent in {missing}",
                }
            )
            continue
        zl, it = pair["ZL"], pair["IT"]
        for field in ("kind", "block", "line", "coordinate"):
            if str(zl[field]) != str(it[field]):
                disagreements.append(
                    {
                        "page": page,
                        "locus_number": number,
                        "field": field,
                        "ZL": zl[field],
                        "IT": it[field],
                        "reason": f"{field} differs",
                    }
                )
        if zl["locus_id"] != it["locus_id"] and zl["kind"] == it["kind"]:
            disagreements.append(
                {
                    "page": page,
                    "locus_number": number,
                    "field": "locus_id",
                    "ZL": zl["locus_id"],
                    "IT": it["locus_id"],
                    "reason": "position mark or type code differs while kind agrees",
                }
            )

    write_tsv(
        HERE / "disagreements.tsv",
        disagreements,
        ["page", "locus_number", "field", "ZL", "IT", "reason"],
    )
    write_tsv(
        HERE / "resistant.tsv",
        resistant_rows,
        ["edition", "page", "locus_id", "reason"],
    )

    print(f"prediction_commit=f5d115b2ab942efac337f229c46cfcc22598b6e7")
    print(f"disagreements={len(disagreements)} resistant={len(resistant_rows)}")
    for code, _label, filename in EDITIONS:
        print(f"EDITION\t{code}\tfile={filename}")
        for page in SIDES:
            rows = [row for row in map_rows[code] if row["page"] == page]
            blocks = len({row["block"] for row in rows})
            kinds = sorted({row["kind"] for row in rows})
            print(f"SIDE\t{code}\t{page}\tloci={len(rows)}\tblocks={blocks}\tkinds={kinds}")
            for row in rows:
                print(f"ROW\t{code}\t{row['locus_id']}\t{row['coordinate']}")


if __name__ == "__main__":
    main()
