#!/usr/bin/env python3
"""Walk the third braid leg and score page-level line-echo excess.

Copied from attacks/shelly/round2-vector/vector_search.py. The coordinate
rules are unchanged. The stations and the gates are the ones frozen in
this folder's PREDICTION.md. This script does not choose them. It writes
run.txt and stations.tsv next to itself.

The echo null is currier_echo.apply_null: one generator, seed 2130,
9,999 local swaps, file order, then each visited page is summed out of
that stream. Importing echoes.py would rewrite Voynich.phext, so the
port in attacks/shelly/currier-echo/currier_echo.py is used instead.
"""

from __future__ import annotations

import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "attacks" / "shelly" / "currier-echo"))

import currier_echo as echo  # noqa: E402

SEED = 2130
N_PERM = 9999
N_REPORT = echo.N_REPORT

# F is the round-2 far-field target. P3 is Penny's round-2 coordinate.
# Stations use tenths: 10*P_k = 10*F + k*(P3-F).
F = np.array([99, 99, 1, 1, 99, 99, 99, 99, 1], dtype=np.int64)
P3 = np.array([13, 76, 1, 1, 2, 2, 1, 1, 1], dtype=np.int64)
DELTA = P3 - F

SECTION = {"T": 1, "H": 2, "A": 3, "B": 4, "P": 5, "C": 6, "S": 7, "Z": 8}
SECTION_NAME = {
    "H": "herbal",
    "A": "astronomical",
    "Z": "zodiac",
    "C": "cosmological",
    "B": "biological",
    "P": "pharmaceutical",
    "S": "stars",
    "T": "text",
}

# Published stakes. The locus is the one named in the baseline scroll.
# Aeon's scroll names a block and a line on f8v, not an IVTFF locus number.
STAKES = (
    ("Rona", "f1r.1", (1, 1, 1, 1, 1, 1, 1, 1, 1)),
    ("Lumora", "f1r.2", (1, 1, 1, 1, 1, 1, 1, 2, 1)),
    ("Penny", "f2r.14", (1, 2, 1, 2, 1, 1, 1, 14, 2)),
    ("Shelly", "f3r.1", (1, 3, 1, 2, 1, 1, 1, 1, 1)),
    ("Aeon", "f8v block 3 line 4", (1, 8, 2, 2, 1, 1, 3, 4, 1)),
    ("Eira", "f80v.32", (13, 80, 2, 4, 2, 2, 7, 32, 1)),
    ("phextifier", "f88v.17", (15, 88, 2, 5, 1, 1, 1, 17, 1)),
    ("Emi Prime", "f99r.17", (19, 99, 1, 5, 1, 1, 1, 17, 1)),
)

# Round-1 page excess for f3r, from currier-echo/run.txt at the 9,999-draw
# stream. A mismatch means this walk is not on that stream.
F3R_PUBLISHED = {
    "ZL": (185.2828, 0.0000, 301.3346, 12),
    "IT": (153.2197, 0.0000, 270.0876, 12),
}

AXIS = ("quire", "folio", "side", "section", "language", "hand", "block", "line", "kind")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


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


def parse_header_body(body: str) -> dict:
    return dict(echo.VAR_RE.findall(body.replace(">", " ")))


def page_axes(page: str, variables: dict) -> tuple[int, int, int, int, int, int]:
    quire_letter = variables.get("Q", "")
    quire = ord(quire_letter) - ord("A") + 1 if len(quire_letter) == 1 and quire_letter.isalpha() else 0
    folio_match = echo.FOLIO_RE.match(page)
    folio = int(folio_match.group(1)) if folio_match else 0
    side_match = __import__("re").match(r"f\d+([rv])", page)
    side = {"r": 1, "v": 2}.get(side_match.group(1) if side_match else "", 0)
    section = SECTION.get(variables.get("I", ""), 0)
    language_letter = variables.get("L")
    language = {"A": 1, "B": 2}.get(language_letter, 0)
    hand_raw = variables.get("H", "")
    hand = int(hand_raw) if hand_raw.isdigit() else 0
    return quire, folio, side, section, language, hand


def load_loci(filename: str):
    """Every locus, in file order, with the frozen native coordinate."""
    import re

    path = ROOT / filename
    headers = {}
    duplicates = []
    unknown_sections = Counter()
    current_loci = []
    page_loci = {}
    page_order = []
    locus_re = re.compile(r"^<((f\w+))\.([^,>]+),([^>]+)>")
    for line in path.read_text().splitlines():
        header = echo.HEAD_RE.match(line)
        if header:
            page, body = header.groups()
            if page in headers:
                duplicates.append(page)
                continue
            headers[page] = parse_header_body(body)
            continue
        if not line.startswith("<"):
            continue
        match = locus_re.match(line)
        if not match:
            continue
        _full, page, number, code = match.groups()
        mark = code[:1]
        type_code = code[1:]
        if page not in page_loci:
            page_loci[page] = []
            page_order.append(page)
        text = line.split(">", 1)[1]
        locus = {
            "page": page,
            "number": number,
            "code": code,
            "mark": mark,
            "type": type_code,
            "text": text,
            "locus": f"{page}.{number},{code}",
            "order": len(current_loci),
        }
        page_loci[page].append(locus)
        current_loci.append(locus)
        section_letter = headers.get(page, {}).get("I")
        if section_letter and section_letter not in SECTION:
            unknown_sections[section_letter] += 1

    for page in page_order:
        variables = headers.get(page, {})
        base = page_axes(page, variables)
        block = 0
        line_index = 0
        previous_closed = True
        for locus in page_loci[page]:
            opens = previous_closed or locus["mark"] != "+" or "<%>" in locus["text"]
            if opens:
                block += 1
                line_index = 1
            else:
                line_index += 1
            kind = kind_of(locus["type"])
            coord = np.array([*base, block, line_index, kind], dtype=np.int64)
            locus["block"] = block
            locus["line"] = line_index
            locus["kind"] = kind
            locus["coord"] = coord
            locus["variables"] = variables
            previous_closed = "<$>" in locus["text"]
    return {
        "filename": filename,
        "headers": headers,
        "duplicates": duplicates,
        "loci": current_loci,
        "unknown_sections": unknown_sections,
        "pages": page_order,
    }


def p0_only_index(edition_loci, page: str, number: str):
    """Emi's P0 block and within-block line, for the stake note only."""
    block = 0
    line_index = 0
    active = False
    found = None
    for locus in edition_loci:
        if locus["page"] != page:
            if found:
                break
            continue
        selected = locus["mark"] in "@+*" and locus["type"] == "P0"
        if not selected:
            active = False
            continue
        if (not active) or locus["mark"] != "+" or "<%>" in locus["text"]:
            block += 1
            line_index = 1
        else:
            line_index += 1
        active = "<$>" not in locus["text"]
        if locus["number"] == number:
            found = (block, line_index)
    return found


def fmt_coord(coord) -> str:
    q, f, s, sec, lang, hand, block, line, kind = (int(x) for x in coord)
    return f"{q}.{f}.{s}/{sec}.{lang}.{hand}/{block}.{line}.{kind}"


def station_x10(k: int) -> np.ndarray:
    return 10 * F + k * DELTA


def station_float(k: int) -> np.ndarray:
    return F.astype(np.float64) + (k / 10.0) * DELTA.astype(np.float64)


def squared_tenths(coord: np.ndarray, target_x10: np.ndarray) -> int:
    diff = coord.astype(np.int64) * 10 - target_x10
    return int(diff @ diff)


def euclidean(sq_tenths: int) -> float:
    return (sq_tenths ** 0.5) / 10.0


def nearest(loci, k: int):
    target = station_x10(k)
    best = None
    best_sq = None
    ties = 0
    for locus in loci:
        sq = squared_tenths(locus["coord"], target)
        if best_sq is None or sq < best_sq:
            best = locus
            best_sq = sq
            ties = 1
        elif sq == best_sq:
            ties += 1
    return best, best_sq, ties


def midranks(values: np.ndarray) -> np.ndarray:
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=np.float64)
    sorted_values = values[order]
    start = 0
    while start < len(values):
        stop = start
        while stop + 1 < len(values) and sorted_values[stop + 1] == sorted_values[start]:
            stop += 1
        average = 0.5 * ((start + 1) + (stop + 1))
        ranks[order[start : stop + 1]] = average
        start = stop + 1
    return ranks


def spearman(left: np.ndarray, right: np.ndarray):
    left_ranks = midranks(left)
    right_ranks = midranks(right)
    if float(np.std(left_ranks)) == 0.0 or float(np.std(right_ranks)) == 0.0:
        return None
    return float(np.corrcoef(left_ranks, right_ranks)[0, 1])


def permutation_p(observed, statistic, rng):
    """(1 + shuffles at least as extreme in absolute value) / (N + 1)."""
    if observed is None:
        return None, 0
    hits = 0
    for _ in range(N_PERM):
        value = statistic(rng)
        if value is not None and abs(value) >= abs(observed) - 1e-12:
            hits += 1
    return (1 + hits) / (N_PERM + 1), hits


def header_letters(locus):
    variables = locus["variables"]
    section = variables.get("I") or "missing"
    language = variables.get("L") or "missing"
    hand = variables.get("H") or "missing"
    return section, language, hand


def stake_rows(edition_name, pack):
    rows = []
    by_key = {}
    for locus in pack["loci"]:
        by_key.setdefault((locus["page"], locus["number"]), locus)
    for name, label, published in STAKES:
        published_arr = np.array(published, dtype=np.int64)
        named = None
        note = ""
        if label.endswith("block 3 line 4"):
            matches = [
                locus
                for locus in pack["loci"]
                if locus["page"] == "f8v" and locus["block"] == 3 and locus["line"] == 4
            ]
            if matches:
                named = matches[0]
                if len(matches) > 1:
                    note = f"{len(matches)} loci share f8v block 3 line 4; manuscript order keeps the first"
            else:
                note = "no locus on f8v has block 3 line 4"
        else:
            page, number = label.rsplit(".", 1)
            named = by_key.get((page, number))
            if named is None:
                note = "named locus is absent from this edition"
        if named is None:
            rows.append(
                {
                    "edition": edition_name,
                    "stake": name,
                    "named": label,
                    "locus": "",
                    "computed": "",
                    "published": fmt_coord(published_arr),
                    "match": "no",
                    "differ": "locus absent",
                    "p0_block_line": "",
                    "note": note,
                }
            )
            continue
        differ = [AXIS[i] for i in range(9) if int(named["coord"][i]) != int(published_arr[i])]
        p0 = ""
        if named["type"] == "P0" and named["mark"] in "@+*":
            indexed = p0_only_index(pack["loci"], named["page"], named["number"])
            if indexed:
                p0 = f"{indexed[0]}.{indexed[1]}"
        carried = [
            locus["locus"]
            for locus in pack["loci"]
            if np.array_equal(locus["coord"], published_arr)
        ]
        carry_note = ""
        if carried:
            carry_note = "published coordinate is occupied by " + ",".join(carried[:4])
        elif not differ:
            carry_note = "published coordinate is this locus"
        else:
            carry_note = "no locus has the published coordinate"
        rows.append(
            {
                "edition": edition_name,
                "stake": name,
                "named": label,
                "locus": named["locus"],
                "computed": fmt_coord(named["coord"]),
                "published": fmt_coord(published_arr),
                "match": "yes" if not differ else "no",
                "differ": ",".join(differ) if differ else "",
                "p0_block_line": p0,
                "note": " ".join(part for part in (note, carry_note) if part),
            }
        )
    return rows


def worked_example_note(pack):
    """Aeon's round-1 writeup names f8r.17 at phext block 3 line 4. Not a stake."""
    found = [locus for locus in pack["loci"] if locus["page"] == "f8r" and locus["number"] == "17"]
    if not found:
        return "f8r.17 absent"
    locus = found[0]
    p0 = p0_only_index(pack["loci"], "f8r", "17")
    p0_text = f"{p0[0]}.{p0[1]}" if p0 else "not a P0 paragraph line"
    return (
        f"f8r.17 coordinate {fmt_coord(locus['coord'])} "
        f"locus={locus['locus']} P0-only block.line={p0_text}"
    )


def page_stats_map(edition):
    stats = {}
    for row in edition["page_rows"]:
        summary = echo.summarize([row], N_REPORT)
        stats[row["page"]] = summary
    return stats


def check_f3r(code, stats):
    summary = stats.get("f3r")
    if summary is None:
        return f"CHECK\t{code}\tf3r\tMISSING"
    got = (
        round(summary["excess"], 4),
        round(summary["ex_lo"], 4),
        round(summary["ex_hi"], 4),
        summary["line_pairs"],
    )
    target = F3R_PUBLISHED[code]
    status = "PASS" if got == target else "FAIL"
    return (
        f"CHECK\t{code}\tf3r\t{status}\t"
        f"excess={summary['excess']:.4f} interval=[{summary['ex_lo']:.4f}, {summary['ex_hi']:.4f}] "
        f"line_pairs={summary['line_pairs']} published={target}"
    )


def monotone_clause(stations):
    usable = [row for row in stations if row["excess"] is not None]
    if len(usable) < 3:
        return {"n": len(usable), "r": None, "p": None, "sign": None, "verdict": "not computed"}
    index = np.array([row["k"] for row in usable], dtype=np.float64)
    excess = np.array([row["excess"] for row in usable], dtype=np.float64)
    observed = spearman(index, excess)
    rng = np.random.default_rng(SEED)
    hits_box = {"hits": 0}

    def statistic(_rng=rng, _index=index, _excess=excess):
        shuffled = _rng.permutation(_excess)
        return spearman(_index, shuffled)

    # permutation_p calls statistic(rng) but statistic ignores the argument
    # and draws from the closed-over generator. Keep that generator exclusive.
    p, hits = permutation_p(observed, statistic, rng)
    sign = None if observed is None else ("positive" if observed > 0 else "negative" if observed < 0 else "zero")
    return {"n": len(usable), "r": observed, "p": p, "sign": sign, "hits": hits, "verdict": "computed"}


def distinct_pages(stations):
    seen = []
    for row in stations:
        if row["excess"] is None:
            continue
        if any(item["page"] == row["page"] for item in seen):
            continue
        seen.append(row)
    return seen


def language_contrast(pages):
    kept = [row for row in pages if row["language"] in ("A", "B")]
    labels = [row["language"] for row in kept]
    excess = np.array([row["excess"] for row in kept], dtype=np.float64)
    n_a = labels.count("A")
    n_b = labels.count("B")
    if n_a == 0 or n_b == 0:
        return {"n_a": n_a, "n_b": n_b, "diff": None, "p": None}
    observed = float(excess[np.array(labels) == "B"].mean() - excess[np.array(labels) == "A"].mean())
    rng = np.random.default_rng(SEED)
    label_arr = np.array(labels)

    def statistic(_rng=rng, _labels=label_arr, _excess=excess):
        shuffled = _rng.permutation(_labels)
        return float(_excess[shuffled == "B"].mean() - _excess[shuffled == "A"].mean())

    p, hits = permutation_p(observed, statistic, rng)
    return {"n_a": n_a, "n_b": n_b, "diff": observed, "p": p, "hits": hits}


def band_contrast(pages):
    """Mean excess on folios 76–99 minus mean excess on the other leg pages."""
    if not pages:
        return {"n_band": 0, "n_rest": 0, "diff": None, "p": None}
    in_band = np.array([76 <= row["folio"] <= 99 for row in pages])
    n_band = int(in_band.sum())
    n_rest = int((~in_band).sum())
    excess = np.array([row["excess"] for row in pages], dtype=np.float64)
    if n_band == 0 or n_rest == 0:
        return {
            "n_band": n_band,
            "n_rest": n_rest,
            "diff": None,
            "p": None,
            "band_pages": [row["page"] for row, flag in zip(pages, in_band) if flag],
            "rest_pages": [row["page"] for row, flag in zip(pages, in_band) if not flag],
        }
    observed = float(excess[in_band].mean() - excess[~in_band].mean())
    rng = np.random.default_rng(SEED)

    def statistic(_rng=rng, _excess=excess, _n=n_band):
        choice = _rng.permutation(len(_excess))[:_n]
        mask = np.zeros(len(_excess), dtype=bool)
        mask[choice] = True
        return float(_excess[mask].mean() - _excess[~mask].mean())

    p_value, hits = permutation_p(observed, statistic, rng)
    return {
        "n_band": n_band,
        "n_rest": n_rest,
        "diff": observed,
        "p": p_value,
        "hits": hits,
        "band_mean": float(excess[in_band].mean()),
        "rest_mean": float(excess[~in_band].mean()),
        "band_pages": [row["page"] for row, flag in zip(pages, in_band) if flag],
        "rest_pages": [row["page"] for row, flag in zip(pages, in_band) if not flag],
    }


def strictly_monotone(values):
    if len(values) < 2:
        return "too short"
    diffs = [b - a for a, b in zip(values, values[1:])]
    if all(diff > 0 for diff in diffs):
        return "strictly increasing"
    if all(diff < 0 for diff in diffs):
        return "strictly decreasing"
    return "not strictly monotone"


def write_tsv(path: Path, rows, columns):
    lines = ["\t".join(columns)]
    for row in rows:
        lines.append("\t".join("" if row.get(column) is None else str(row.get(column)) for column in columns))
    path.write_text("\n".join(lines) + "\n")


def fmt_excess(summary):
    if summary is None:
        return "no eligible block"
    return (
        f"line_pairs={summary['line_pairs']} observed_per_10k={summary['obs']:.4f} "
        f"null_mean_per_10k={summary['null_mean']:.4f} excess_per_10k={summary['excess']:.4f} "
        f"excess_95=[{summary['ex_lo']:.4f}, {summary['ex_hi']:.4f}] "
        f"includes_zero={summary['includes_zero']}"
    )


def main():
    skip_echo = "--no-echo" in sys.argv
    packs = []
    for number, code, _label, filename in echo.EDITIONS:
        print(f"crosswalk {code}", file=sys.stderr)
        pack = load_loci(filename)
        pack["code"] = code
        pack["edition_number"] = number
        packs.append(pack)

    stake_table = []
    for pack in packs:
        stake_table.extend(stake_rows(pack["code"], pack))

    editions = []
    page_stats = {}
    checks = []
    if not skip_echo:
        print("loading echo blocks and building strict matrices", file=sys.stderr)
        editions = [echo.load_edition(*spec) for spec in echo.EDITIONS]
        print(f"null stream, {N_REPORT} local swaps, seed {SEED}", file=sys.stderr)
        for edition in editions:
            echo.apply_null(edition, N_REPORT, SEED)
            page_stats[edition["code"]] = page_stats_map(edition)
            checks.append(check_f3r(edition["code"], page_stats[edition["code"]]))
            edition["matrices"] = []

    station_rows = []
    for pack in packs:
        code = pack["code"]
        stats = page_stats.get(code, {})
        for k in range(11):
            locus, sq, ties = nearest(pack["loci"], k)
            summary = stats.get(locus["page"]) if stats else None
            section, language, hand = header_letters(locus)
            point = station_float(k)
            label_loci = sum(1 for item in pack["loci"] if item["page"] == locus["page"] and int(item["kind"]) == 2)
            station_rows.append(
                {
                    "edition": code,
                    "k": k,
                    "station": " ".join(f"{value:.1f}" for value in point),
                    "page": locus["page"],
                    "locus": locus["locus"],
                    "folio": int(locus["coord"][1]),
                    "distance": f"{euclidean(sq):.6f}",
                    "sq_tenths": sq,
                    "ties": ties,
                    "coordinate": fmt_coord(locus["coord"]),
                    "I": section,
                    "L": language,
                    "H": hand,
                    "line_pairs": None if summary is None else summary["line_pairs"],
                    "excess": None if summary is None else f"{summary['excess']:.4f}",
                    "ex_lo": None if summary is None else f"{summary['ex_lo']:.4f}",
                    "ex_hi": None if summary is None else f"{summary['ex_hi']:.4f}",
                    "includes_zero": None if summary is None else summary["includes_zero"],
                    "block": int(locus["block"]),
                    "line": int(locus["line"]),
                    "kind": int(locus["kind"]),
                    "label_loci": label_loci,
                    "_excess": None if summary is None else float(summary["excess"]),
                    "_summary": summary,
                    "_language": language,
                    "_section": section,
                    "_hand": hand,
                }
            )

    analyses = {}
    for pack in packs:
        code = pack["code"]
        rows = [row for row in station_rows if row["edition"] == code]
        prepared = []
        for row in rows:
            prepared.append(
                {
                    "k": row["k"],
                    "page": row["page"],
                    "folio": row["folio"],
                    "excess": row["_excess"],
                    "language": row["_language"],
                    "section": row["_section"],
                    "hand": row["_hand"],
                    "line_pairs": row["line_pairs"],
                    "kind": row["kind"],
                    "label_loci": row["label_loci"],
                    "locus": row["locus"],
                }
            )
        clause = monotone_clause(prepared) if not skip_echo else {"verdict": "not run"}
        pages = distinct_pages(prepared) if not skip_echo else []
        band = band_contrast(pages) if not skip_echo else {}
        destination = next(row for row in prepared if row["k"] == 10)
        exact = [locus["locus"] for locus in pack["loci"] if np.array_equal(locus["coord"], P3)]
        header = pack["headers"].get("f76r")
        header_axes = page_axes("f76r", header) if header is not None else None
        header_note = "f76r header absent"
        if header_axes is not None:
            names = ("quire", "folio", "side", "section", "language", "hand")
            differ = [names[i] for i in range(6) if int(header_axes[i]) != int(P3[i])]
            header_note = (
                f"Q={header.get('Q')} I={header.get('I')} L={header.get('L')} H={header.get('H')} "
                f"axes={tuple(int(x) for x in header_axes)} "
                f"differ_from_P3={','.join(differ) if differ else 'none'}"
            )
        visited = []
        for row in prepared:
            if any(item["page"] == row["page"] for item in visited):
                continue
            visited.append(row)
        analyses[code] = {
            "clause": clause,
            "band": band,
            "on_folio_76": destination["folio"] == 76,
            "on_f76r": destination["page"] == "f76r",
            "destination": destination,
            "exact_p3": exact,
            "header_note": header_note,
            "station_monotone": strictly_monotone(
                [row["excess"] for row in prepared if row["excess"] is not None]
            ),
            "pages": pages,
            "visited": visited,
            "path": [(row["k"], row["page"], row["folio"], row["language"]) for row in prepared],
        }

    lines = []
    lines.append("prediction_commit=bddb5d9355dce821178900e4c25e7bb1b04871a9")
    lines.append("leg=F (99,99,1, 1,99,99, 99,99,1) to P3 (13,76,1, 1,2,2, 1,1,1)")
    lines.append(f"seed={SEED} echo_draws={N_REPORT} permutations={N_PERM}")
    lines.append("distance=euclidean on tenths; tie break=manuscript order")
    lines.append(
        "section_codes T=1 H=2 A=3 B=4 P=5 C=6 S=7 Z=8; "
        "language A=1 B=2 other=0; hand integer or 0; kind P0=1 L*=2 otherP=3 C*=4 R*=5 else=6"
    )
    for pack in packs:
        coords = [tuple(int(x) for x in locus["coord"]) for locus in pack["loci"]]
        grouped = {}
        for locus, coord in zip(pack["loci"], coords):
            grouped.setdefault(coord, []).append(locus["page"])
        colliding = {coord: pages for coord, pages in grouped.items() if len(pages) > 1}
        collisions = len(colliding)
        cross_page = sum(1 for pages in colliding.values() if len(set(pages)) > 1)
        same_page = collisions - cross_page
        zeros = Counter()
        for locus in pack["loci"]:
            for axis, value in zip(AXIS, locus["coord"]):
                if int(value) == 0:
                    zeros[axis] += 1
        kinds = Counter(int(locus["kind"]) for locus in pack["loci"])
        sections = Counter(pack["headers"].get(page, {}).get("I", "missing") for page in pack["pages"])
        lines.append(
            f"CROSSWALK\t{pack['code']}\tfile={pack['filename']}\tsha256={sha256(ROOT / pack['filename'])}\t"
            f"loci={len(pack['loci'])}\tpages={len(pack['pages'])}\t"
            f"duplicate_headers={','.join(pack['duplicates']) or 'none'}\t"
            f"coordinate_collisions={collisions}\tcross_page={cross_page}\tsame_page={same_page}\t"
            f"unknown_sections={dict(pack['unknown_sections']) or 'none'}"
        )
        lines.append(
            f"ZEROS\t{pack['code']}\t" + " ".join(f"{axis}={zeros[axis]}" for axis in AXIS)
        )
        lines.append(f"KINDS\t{pack['code']}\t" + " ".join(f"{kind}:{count}" for kind, count in sorted(kinds.items())))
        lines.append(
            f"SECTIONS\t{pack['code']}\t"
            + " ".join(f"{letter}:{sections[letter]}" for letter in sorted(sections, key=lambda item: (item is None, str(item))))
        )
        lines.append(f"WORKED_EXAMPLE\t{pack['code']}\t{worked_example_note(pack)}")
    for row in stake_table:
        lines.append(
            f"STAKE\t{row['edition']}\t{row['stake']}\tnamed={row['named']}\t"
            f"locus={row['locus']}\tcomputed={row['computed']}\tpublished={row['published']}\t"
            f"match={row['match']}\tdiffer={row['differ']}\t"
            f"p0_only_block.line={row['p0_block_line']}\t{row['note']}"
        )
    for check in checks:
        lines.append(check)

    for row in station_rows:
        lines.append(
            f"STATION\t{row['edition']}\tk={row['k']}\tP={row['station']}\t"
            f"page={row['page']}\tlocus={row['locus']}\tcoordinate={row['coordinate']}\t"
            f"distance={row['distance']}\tsq_tenths={row['sq_tenths']}\tties={row['ties']}\t"
            f"folio={row['folio']}\tkind={row['kind']}\tlabel_loci={row['label_loci']}\t"
            f"$I={row['I']}\t$L={row['L']}\t$H={row['H']}\t{fmt_excess(row['_summary'])}"
        )

    verdicts = {}
    for code, analysis in analyses.items():
        clause = analysis["clause"]
        if clause.get("verdict") == "computed" and clause["p"] is not None:
            if clause["p"] > 0.05:
                verdict = "held"
            else:
                verdict = "significant"
        else:
            verdict = "not computed"
        verdicts[code] = {"verdict": verdict, "sign": clause.get("sign"), "p": clause.get("p"), "r": clause.get("r")}
        lines.append(
            f"CLAUSE\t{code}\tn={clause.get('n')}\tspearman={clause.get('r')}\t"
            f"p={clause.get('p')}\tsign={clause.get('sign')}\t"
            f"station_sequence={analysis['station_monotone']}"
        )
        destination = analysis["destination"]
        lines.append(
            f"DESTINATION\t{code}\tpage={destination['page']}\tlocus={destination['locus']}\t"
            f"folio={destination['folio']}\ton_folio_76={analysis['on_folio_76']}\t"
            f"on_f76r={analysis['on_f76r']}\tkind={destination['kind']}\t"
            f"exact_P3={','.join(analysis['exact_p3']) or 'none'}\t{analysis['header_note']}"
        )
        band = analysis["band"]
        lines.append(
            f"BAND\t{code}\tn_band={band.get('n_band')}\tn_rest={band.get('n_rest')}\t"
            f"band_mean={band.get('band_mean')}\trest_mean={band.get('rest_mean')}\t"
            f"band_minus_rest={band.get('diff')}\tp={band.get('p')}\t"
            f"band_pages={','.join(band.get('band_pages') or [])}\t"
            f"rest_pages={','.join(band.get('rest_pages') or [])}"
        )
        lines.append(
            "PATH\t"
            + code
            + "\t"
            + ",".join(f"{k}:{page}:f{folio}:{language}" for k, page, folio, language in analysis["path"])
        )
        for page in analysis["visited"]:
            excess_text = "no eligible block" if page["excess"] is None else f"{page['excess']:.4f}"
            lines.append(
                f"PATH_PAGE\t{code}\tfirst_k={page['k']}\tpage={page['page']}\tfolio={page['folio']}\t"
                f"$I={page['section']}\t$L={page['language']}\t$H={page['hand']}\t"
                f"nearest_kind={page['kind']}\tlabel_loci={page['label_loci']}\t"
                f"carries_labels={page['label_loci'] > 0}\t"
                f"line_pairs={page['line_pairs']}\texcess={excess_text}"
            )

    signs = [verdicts[code]["sign"] for code in verdicts if verdicts[code]["p"] is not None and verdicts[code]["p"] <= 0.05]
    both_significant = len(signs) == 2 and all(item is not None for item in signs)
    same_sign = both_significant and signs[0] == signs[1] and signs[0] in ("positive", "negative")
    both_held = all(verdicts[code]["verdict"] == "held" for code in verdicts) and len(verdicts) == 2
    if same_sign:
        overall = "failed"
    elif both_held:
        overall = "held"
    elif verdicts:
        overall = "mixed"
    else:
        overall = "not run"
    destination_holds = bool(analyses) and all(analyses[code]["on_folio_76"] for code in analyses)
    if not analyses:
        prediction = "not run"
    elif (not destination_holds) or same_sign:
        prediction = "failed"
    else:
        prediction = "held"
    lines.append(
        "OVERALL\tmonotone="
        + overall
        + "\tshared_trend="
        + ("yes" if same_sign else "no")
        + "\t"
        + " ".join(
            f"{code}:r={verdicts[code]['r']}:p={verdicts[code]['p']}:sign={verdicts[code]['sign']}"
            for code in verdicts
        )
    )
    lines.append(
        "OVERALL\tdestination="
        + ("held" if destination_holds else "missed")
        + "\t"
        + " ".join(
            f"{code}:page={analyses[code]['destination']['page']}:folio={analyses[code]['destination']['folio']}"
            for code in analyses
        )
    )
    lines.append(f"OVERALL\tprediction={prediction}")
    text = "\n".join(lines) + "\n"
    (HERE / "run.txt").write_text(text)

    public_rows = []
    for row in station_rows:
        public = {key: value for key, value in row.items() if not key.startswith("_")}
        public_rows.append(public)
    write_tsv(
        HERE / "stations.tsv",
        public_rows,
        [
            "edition",
            "k",
            "station",
            "page",
            "locus",
            "distance",
            "sq_tenths",
            "ties",
            "coordinate",
            "I",
            "L",
            "H",
            "line_pairs",
            "excess",
            "ex_lo",
            "ex_hi",
            "includes_zero",
            "folio",
            "kind",
            "label_loci",
        ],
    )
    print(text, end="")


if __name__ == "__main__":
    main()
