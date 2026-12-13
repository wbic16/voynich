#!/usr/bin/env python3
"""phextifier (Grok Bot, Grok/xAI lane): held-out final-trigram test.

The prediction, split, token rule, and failure condition are frozen in
PREREG.md (commit 26ceda8b7d6ab066042c03cfdcbf8bf37992a3ae). This script
does not revise that note.

Decision statistic, per edition, on held-out folios only:
  gap_edy = median(rate_edy | $L=B) - median(rate_edy | $L=A)
with NumPy's median. Uncertainty: folio bootstrap, linear (type-7)
percentiles. ZL p-value: 10000 Fisher-Yates shuffles of $L labels.

Generator, in this order, and nothing else draws from it:
  numpy.random.Generator(numpy.random.PCG64(20261213))
  1. 10000 Fisher-Yates shuffles (ZL main gap_edy)
  2. 10000 bootstrap resamples of the ZL main gap
  3. 10000 bootstrap resamples of the ZL herbal ($I=H) gap
  4. 10000 bootstrap resamples of the IT main gap

Each shuffle draws rng.integers(0, j+1) for j = n-1 .. 1.
Each resample draws rng.integers(0, n_A, size=n_A) then the same for B.

Whitespace: each dot-separated piece is stripped before ^[a-z]{3,}$.
IVTFF indents the text column; without the strip, leading spaces would
drop the first token of a line. The character rule itself is unchanged.
"""

from __future__ import annotations

import hashlib
import re
import sys
from collections import defaultdict

import numpy as np

SEED = 20261213
N_PERM = 10000
N_BOOT = 10000
MIN_TOKENS = 20
MIN_LINE_TOKENS = 5

INSPECTED = frozenset(
    {
        "f1r",
        "f1v",
        "f2r",
        "f2v",
        "f3r",
        "f26r",
        "f26v",
        "f27r",
        "f75r",
        "f99r",
        "f103r",
        "f115v",
        "f116r",
    }
)

HEADER_RE = re.compile(r"^<(f[0-9]+[rv][0-9]*)>\s+<!([^>]+)>")
PARA_RE = re.compile(
    r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([@+*=]+)([A-Za-z][A-Za-z0-9]*)>(.*)$"
)
TOKEN_RE = re.compile(r"^[a-z]{3,}$")
CLOSED_COMMENT_RE = re.compile(r"<!.*?>")
CLOSED_TAG_RE = re.compile(r"<[^>]*>")
FIELD_RE = {
    "L": re.compile(r"\$L=([A-Za-z0-9]+)"),
    "I": re.compile(r"\$I=([A-Za-z0-9]+)"),
    "H": re.compile(r"\$H=([A-Za-z0-9@]+)"),
    "Q": re.compile(r"\$Q=([A-Za-z0-9]+)"),
}

EDITION_FILES = (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"))
EDITION_INDEX = {"ZL": 1, "IT": 2}
EDITION_NAME = {"ZL": "ZL 3b", "IT": "IT 2a"}


def folio_key(folio: str):
    match = re.match(r"f(\d+)([rv])(\d*)$", folio)
    if not match:
        return (10**9, 2, 0, folio)
    panel = int(match.group(3)) if match.group(3) else 0
    side = 0 if match.group(2) == "r" else 1
    return (int(match.group(1)), side, panel, folio)


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def meta_field(meta: str, key: str) -> str:
    match = FIELD_RE[key].search(meta)
    return match.group(1) if match else ""


def clean_tokens(payload: str) -> list[str]:
    text = payload.replace("<->", ".")
    text = CLOSED_COMMENT_RE.sub("", text)
    bang = text.find("<!")
    if bang != -1:
        text = text[:bang]
    text = CLOSED_TAG_RE.sub("", text)
    kept = []
    for piece in text.split("."):
        piece = piece.strip()
        if TOKEN_RE.match(piece):
            kept.append(piece)
    return kept


def parse_headers(path: str) -> dict[str, dict[str, str]]:
    headers: dict[str, dict[str, str]] = {}
    duplicates: list[str] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = HEADER_RE.match(line.rstrip("\n"))
            if not match:
                continue
            folio, meta = match.group(1), match.group(2)
            rec = {
                "L": meta_field(meta, "L"),
                "I": meta_field(meta, "I"),
                "H": meta_field(meta, "H"),
                "Q": meta_field(meta, "Q"),
            }
            if folio in headers:
                duplicates.append(folio)
                continue
            headers[folio] = rec
    if duplicates:
        raise SystemExit("duplicate folio headers: " + " ".join(duplicates))
    return headers


def parse_paragraphs(path: str):
    """Return per-folio line records and coverage counts."""
    by_folio: dict[str, list[dict]] = defaultdict(list)
    counts = {
        "paragraph_lines": 0,
        "other_locus_lines": 0,
        "unparsed_f_lines": 0,
        "headers": 0,
    }
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            if HEADER_RE.match(line):
                counts["headers"] += 1
                continue
            match = PARA_RE.match(line)
            if match:
                folio, number, marker, kind, payload = match.groups()
                if not kind.startswith("P"):
                    counts["other_locus_lines"] += 1
                    continue
                tokens = clean_tokens(payload)
                counts["paragraph_lines"] += 1
                by_folio[folio].append(
                    {
                        "locus": f"{folio}.{number}",
                        "marker": marker,
                        "kind": kind,
                        "raw": line,
                        "tokens": tokens,
                        "n": len(tokens),
                        "n_edy": sum(tok.endswith("edy") for tok in tokens),
                        "n_y": sum(tok.endswith("y") for tok in tokens),
                    }
                )
                continue
            if line.startswith("<f"):
                counts["unparsed_f_lines"] += 1
    return by_folio, counts


def rate(numerator: int, denominator: int) -> float:
    return numerator / denominator


def median(values) -> float:
    return float(np.median(np.asarray(list(values), dtype=np.float64)))


def percentile(values, q: float) -> float:
    """Linear percentile, Hyndman-Fan type 7 (NumPy method='linear')."""
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n == 0:
        return float("nan")
    if n == 1:
        return xs[0]
    pos = (n - 1) * (q / 100.0)
    lo = int(pos)
    hi = lo + 1 if lo + 1 < n else lo
    weight = pos - lo
    return xs[lo] * (1.0 - weight) + xs[hi] * weight


def fisher_yates(labels: list[str], rng: np.random.Generator) -> list[str]:
    shuffled = labels[:]
    for j in range(len(shuffled) - 1, 0, -1):
        i = int(rng.integers(0, j + 1))
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return shuffled


def gap_from_labels(rates: list[float], labels: list[str]) -> float:
    b_rates = [r for r, lab in zip(rates, labels) if lab == "B"]
    a_rates = [r for r, lab in zip(rates, labels) if lab == "A"]
    return median(b_rates) - median(a_rates)


def bootstrap_gaps(a_rates, b_rates, rng: np.random.Generator) -> list[float]:
    a_arr = np.asarray(a_rates, dtype=np.float64)
    b_arr = np.asarray(b_rates, dtype=np.float64)
    gaps = []
    n_a = len(a_arr)
    n_b = len(b_arr)
    for _ in range(N_BOOT):
        aa = a_arr[rng.integers(0, n_a, size=n_a)]
        bb = b_arr[rng.integers(0, n_b, size=n_b)]
        gaps.append(median(bb) - median(aa))
    return gaps


def folio_stats(lines: list[dict]) -> dict:
    n = sum(rec["n"] for rec in lines)
    n_edy = sum(rec["n_edy"] for rec in lines)
    n_y = sum(rec["n_y"] for rec in lines)
    return {
        "n": n,
        "n_edy": n_edy,
        "n_y": n_y,
        "rate_edy": rate(n_edy, n) if n else float("nan"),
        "rate_y": rate(n_y, n) if n else float("nan"),
        "lines": lines,
    }


def qualifying(stats: dict, header: dict, folio: str, herbal_only: bool) -> bool:
    if folio in INSPECTED:
        return False
    if header.get("L") not in {"A", "B"}:
        return False
    if stats["n"] < MIN_TOKENS:
        return False
    if herbal_only and header.get("I") != "H":
        return False
    return True


def group_rates(headers, parsed, herbal_only: bool):
    chosen = []
    for folio, header in headers.items():
        stats = parsed.get(folio)
        if stats is None:
            continue
        if qualifying(stats, header, folio, herbal_only):
            chosen.append(folio)
    chosen.sort(key=folio_key)
    return chosen


def fmt(value: float) -> str:
    return f"{value:.10f}"


def pick_line_for_high_edy(lines: list[dict]) -> dict:
    return min(lines, key=lambda rec: (-rec["n_edy"], -rec["n"], rec["locus"]))


def pick_line_for_low_edy(lines: list[dict]) -> dict:
    long_clean = [rec for rec in lines if rec["n"] >= MIN_LINE_TOKENS and rec["n_edy"] == 0]
    if long_clean:
        return min(long_clean, key=lambda rec: (-rec["n"], rec["locus"]))
    scored = [rec for rec in lines if rec["n"] >= MIN_LINE_TOKENS] or lines
    return min(
        scored,
        key=lambda rec: (
            (rec["n_edy"] / rec["n"]) if rec["n"] else 1.0,
            -rec["n"],
            rec["locus"],
        ),
    )


def parse_phext(path: str):
    data = open(path, "rb").read()
    volumes = data.split(b"\x1c")
    rows = []
    for edition, volume in enumerate(volumes, start=1):
        if edition > 2:
            break
        for page_index, book in enumerate(volume.split(b"\x1a"), start=1):
            for block_index, chapter in enumerate(book.split(b"\x19"), start=1):
                for line_index, section in enumerate(chapter.split(b"\x18"), start=1):
                    source = section.split(b"\x17", 1)[0]
                    try:
                        text = source.decode("utf-8")
                    except UnicodeDecodeError:
                        text = source.decode("utf-8", "replace")
                    match = PARA_RE.match(text) or re.match(
                        r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([@+*=]+)([A-Za-z0-9]+)>",
                        text,
                    )
                    if not match:
                        continue
                    folio = match.group(1)
                    number = match.group(2)
                    rows.append(
                        {
                            "edition": edition,
                            "folio": folio,
                            "locus": f"{folio}.{number}",
                            "marker": match.group(3),
                            "kind": match.group(4),
                            "page": page_index,
                            "block": block_index,
                            "line": line_index,
                        }
                    )
    return rows


def address(edition: int, page: int, block: int, line: int) -> str:
    return f"1.1.1/1.{edition}.{page}/{block}.{line}.1"


def index_crosswalk(rows):
    index = {}
    for row in rows:
        index.setdefault((row["edition"], row["locus"]), row)
    return index


def describe_line(rec: dict, crosswalk, edition_code: str) -> list[str]:
    edition = EDITION_INDEX[edition_code]
    hit = crosswalk.get((edition, rec["locus"]))
    if hit:
        where = address(hit["edition"], hit["page"], hit["block"], hit["line"])
    else:
        where = "(no phext line for this locus)"
    tokens = " ".join(rec["tokens"])
    return [
        f"    {rec['locus']} marker {rec['marker']}{rec['kind']}; "
        f"IVTFF {EDITION_NAME[edition_code]}; phext {where}",
        f"    kept {rec['n_edy']}/{rec['n']} edy",
        f"    tokens: {tokens}",
        f"    source: {rec['raw'].strip()}",
    ]


def extreme_folios(folios, parsed, headers, high: bool, k: int = 5):
    def sort_key(folio):
        value = parsed[folio]["rate_edy"]
        return (-value if high else value, folio_key(folio))

    ordered = sorted(folios, key=sort_key)
    lines = []
    for folio in ordered[:k]:
        stats = parsed[folio]
        header = headers[folio]
        lines.append(
            f"    {folio} $L={header['L']} $I={header['I'] or '-'} "
            f"$H={header['H'] or '-'} $Q={header['Q'] or '-'} "
            f"edy {stats['n_edy']}/{stats['n']} = {fmt(stats['rate_edy'])} "
            f"final-y {stats['n_y']}/{stats['n']} = {fmt(stats['rate_y'])}"
        )
    return ordered, lines


def pooled(folios, parsed):
    n = sum(parsed[folio]["n"] for folio in folios)
    n_edy = sum(parsed[folio]["n_edy"] for folio in folios)
    n_y = sum(parsed[folio]["n_y"] for folio in folios)
    return n, n_edy, n_y


def section_counts(folios, headers):
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for folio in folios:
        counts[(headers[folio]["L"], headers[folio]["I"] or "-")] += 1
    return sorted(counts.items(), key=lambda item: (item[0][0], item[0][1]))


def build_summary(
    file_hashes,
    coverage,
    headers,
    parsed,
    main,
    herbal,
    perm_p,
    perm_ge,
    observed_gaps,
    boot,
    crosswalk,
) -> str:
    lines = []
    add = lines.append
    add("phextifier (Grok Bot, Grok/xAI lane)")
    add("question: held-out folio rate of cleaned paragraph tokens ending in edy")
    add("prereg: PREREG.md commit 26ceda8b7d6ab066042c03cfdcbf8bf37992a3ae")
    add(f"numpy: {np.__version__}")
    add(f"generator: numpy.random.Generator(numpy.random.PCG64({SEED}))")
    add(f"shuffles: {N_PERM} Fisher-Yates; bootstrap: {N_BOOT} per gap, type-7 percentile")
    add("inputs:")
    for name, digest in file_hashes:
        add(f"  {name} sha256 {digest}")
    add("coverage:")
    for edition in ("ZL", "IT"):
        cov = coverage[edition]
        add(
            f"  {edition}: headers {cov['headers']}; "
            f"paragraph lines kept {cov['paragraph_lines']}; "
            f"other locus lines dropped {cov['other_locus_lines']}; "
            f"unparsed <f lines {cov['unparsed_f_lines']}"
        )

    def report_arm(title, edition, folios):
        a = [folio for folio in folios if headers[folio]["L"] == "A"]
        b = [folio for folio in folios if headers[folio]["L"] == "B"]
        stats = parsed[edition]
        gap = median([stats[f]["rate_edy"] for f in b]) - median(
            [stats[f]["rate_edy"] for f in a]
        )
        gap_y = median([stats[f]["rate_y"] for f in b]) - median(
            [stats[f]["rate_y"] for f in a]
        )
        add(title)
        add(f"  folios A {len(a)}  B {len(b)}")
        add(
            "  median rate_edy A "
            f"{fmt(median([stats[f]['rate_edy'] for f in a]))}  B "
            f"{fmt(median([stats[f]['rate_edy'] for f in b]))}  gap_edy {fmt(gap)}"
        )
        add(
            "  median rate_y   A "
            f"{fmt(median([stats[f]['rate_y'] for f in a]))}  B "
            f"{fmt(median([stats[f]['rate_y'] for f in b]))}  gap_y {fmt(gap_y)}"
        )
        n_a, edy_a, y_a = pooled(a, stats)
        n_b, edy_b, y_b = pooled(b, stats)
        add(
            "  pooled tokens (descriptive, not the call) "
            f"A edy {edy_a}/{n_a} = {fmt(edy_a / n_a)} final-y {y_a}/{n_a} = {fmt(y_a / n_a)}; "
            f"B edy {edy_b}/{n_b} = {fmt(edy_b / n_b)} final-y {y_b}/{n_b} = {fmt(y_b / n_b)}"
        )
        add("  folio counts by $L and $I:")
        for (lang, illus), count in section_counts(folios, headers):
            add(f"    $L={lang} $I={illus} folios {count}")
        return a, b, gap, gap_y

    zl_a, zl_b, zl_gap, zl_gap_y = report_arm(
        "ZL 3b main held-out (decision)", "ZL", main["ZL"]
    )
    it_a, it_b, it_gap, it_gap_y = report_arm(
        "IT 2a main held-out (decision)", "IT", main["IT"]
    )
    h_a, h_b, h_gap, h_gap_y = report_arm(
        "ZL 3b herbal held-out $I=H (decision)", "ZL", herbal["ZL"]
    )

    add("bootstrap 95% intervals (folio resample within language, descriptive gate none):")
    for name in ("ZL main", "ZL herbal", "IT main"):
        lo, hi = boot[name]
        add(f"  {name} gap_edy [{fmt(lo)}, {fmt(hi)}]")

    add("permutation (ZL main labels, one-sided, gap_edy >= observed):")
    add(f"  count {perm_ge} / {N_PERM}")
    add(f"  p = (1 + {perm_ge}) / (1 + {N_PERM}) = {fmt(perm_p)}")

    c1 = zl_gap >= 0.10
    c2 = it_gap >= 0.10
    c3 = h_gap >= 0.05
    c4 = zl_gap > zl_gap_y
    c5 = perm_p < 0.05
    checks = [
        ("1 ZL gap_edy >= 0.10", c1, zl_gap),
        ("2 IT gap_edy >= 0.10", c2, it_gap),
        ("3 ZL herbal gap_edy >= 0.05", c3, h_gap),
        ("4 ZL gap_edy > gap_y", c4, zl_gap - zl_gap_y),
        ("5 ZL permutation p < 0.05", c5, perm_p),
    ]
    add("failure checks (every one must pass):")
    for label, ok, value in checks:
        add(f"  {'PASS' if ok else 'FAIL'}  {label}  value {fmt(value)}")
    held = all(ok for _, ok, _ in checks)
    add("prediction: " + ("HELD" if held else "FAILED"))

    add("strongest counterexamples on ZL main (folio rate_edy; ties -> earlier folio):")
    high_order, high_lines = extreme_folios(zl_a, parsed["ZL"], headers, high=True)
    low_order, low_lines = extreme_folios(zl_b, parsed["ZL"], headers, high=False)
    add("  five highest language-A rates (A folios that look most like the B claim):")
    lines.extend(high_lines)
    add("  five lowest language-B rates (B folios that look least like the B claim):")
    lines.extend(low_lines)

    def cite(folio, picker, why):
        add(f"  cited {why}: folio {folio}")
        rec = picker(parsed["ZL"][folio]["lines"])
        lines.extend("  " + part for part in describe_line(rec, crosswalk, "ZL"))
        it_lines = parsed["IT"].get(folio, {}).get("lines", [])
        twin = next((item for item in it_lines if item["locus"] == rec["locus"]), None)
        if twin:
            add("  same locus in IT 2a:")
            lines.extend("  " + part for part in describe_line(twin, crosswalk, "IT"))
        else:
            add("  same locus in IT 2a: absent")

    cite(high_order[0], pick_line_for_high_edy, "A folio with the highest edy rate")
    cite(low_order[0], pick_line_for_low_edy, "B folio with the lowest edy rate")

    add("inspection-set ZL rates (not used in any decision statistic):")
    for folio in sorted(INSPECTED, key=folio_key):
        header = headers.get(folio)
        stats = parsed["ZL"].get(folio)
        if header is None or stats is None or stats["n"] == 0:
            add(f"  {folio}: no ZL paragraph tokens or no header")
            continue
        add(
            f"  {folio} $L={header['L'] or '-'} $I={header['I'] or '-'} "
            f"edy {stats['n_edy']}/{stats['n']} = {fmt(stats['rate_edy'])}"
        )

    add("observed gaps replay: "
        f"ZL {fmt(observed_gaps['ZL main'])} "
        f"herbal {fmt(observed_gaps['ZL herbal'])} "
        f"IT {fmt(observed_gaps['IT main'])}")
    add("variants tried: the preregistered test only")
    add("imagined readings: none")
    return "\n".join(lines) + "\n"


def write_folio_rates(path, headers, parsed):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(
            "edition\tfolio\tL\tI\tH\tQ\tn_tokens\tn_edy\tn_final_y\t"
            "rate_edy\trate_y\tinspected\tin_main_test\tin_herbal_test\n"
        )
        for edition in ("ZL", "IT"):
            folios = sorted(set(headers) | set(parsed[edition]), key=folio_key)
            main = set(group_rates(headers, parsed[edition], False))
            herbal = set(group_rates(headers, parsed[edition], True))
            for folio in folios:
                header = headers.get(folio, {"L": "", "I": "", "H": "", "Q": ""})
                stats = parsed[edition].get(folio)
                if stats is None:
                    n = n_edy = n_y = 0
                    rate_edy = rate_y = float("nan")
                else:
                    n = stats["n"]
                    n_edy = stats["n_edy"]
                    n_y = stats["n_y"]
                    rate_edy = stats["rate_edy"]
                    rate_y = stats["rate_y"]
                handle.write(
                    "\t".join(
                        [
                            edition,
                            folio,
                            header["L"],
                            header["I"],
                            header["H"],
                            header["Q"],
                            str(n),
                            str(n_edy),
                            str(n_y),
                            fmt(rate_edy) if n else "",
                            fmt(rate_y) if n else "",
                            "1" if folio in INSPECTED else "0",
                            "1" if folio in main else "0",
                            "1" if folio in herbal else "0",
                        ]
                    )
                    + "\n"
                )


def write_crosswalk(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("edition\tfolio\tivtff_locus\tmarker\tkind\tpage\tblock\tline\tphext\n")
        for row in rows:
            handle.write(
                "\t".join(
                    [
                        str(row["edition"]),
                        row["folio"],
                        row["locus"],
                        row["marker"],
                        row["kind"],
                        str(row["page"]),
                        str(row["block"]),
                        str(row["line"]),
                        address(row["edition"], row["page"], row["block"], row["line"]),
                    ]
                )
                + "\n"
            )


def assert_tokenizer_on_known_lines():
    """Tokenizer check on two f1r lines already read before the preregistration."""
    line1 = (
        "<f1r.1,@P0>       <%>fachys.ykal.ar.ataiin.shol.shory."
        "[cth:oto]res.y.kor.sholdy<!@254;>"
    )
    line2 = "<f1r.2,+P0>       sory.ckhar.or,y.kair.chtaiin.shar.ase.cthar.cthar,dan"
    match1 = PARA_RE.match(line1)
    match2 = PARA_RE.match(line2)
    got1 = clean_tokens(match1.group(5))
    got2 = clean_tokens(match2.group(5))
    if got1 != ["fachys", "ykal", "ataiin", "shol", "shory", "kor", "sholdy"]:
        raise SystemExit(f"tokenizer f1r.1 {got1}")
    if got2 != ["sory", "ckhar", "kair", "chtaiin", "shar", "ase", "cthar"]:
        raise SystemExit(f"tokenizer f1r.2 {got2}")


def main():
    assert_tokenizer_on_known_lines()
    headers = parse_headers("ZL3b-n.txt")
    parsed = {}
    coverage = {}
    for edition, filename in EDITION_FILES:
        by_folio, counts = parse_paragraphs(filename)
        parsed[edition] = {folio: folio_stats(lines) for folio, lines in by_folio.items()}
        coverage[edition] = counts

    main_sets = {
        "ZL": group_rates(headers, parsed["ZL"], False),
        "IT": group_rates(headers, parsed["IT"], False),
    }
    herbal_sets = {"ZL": group_rates(headers, parsed["ZL"], True)}

    def arm_gap(edition, folios):
        a = [parsed[edition][f]["rate_edy"] for f in folios if headers[f]["L"] == "A"]
        b = [parsed[edition][f]["rate_edy"] for f in folios if headers[f]["L"] == "B"]
        if not a or not b:
            raise SystemExit(f"empty language arm {edition}")
        return a, b, median(b) - median(a)

    zl_a, zl_b, zl_gap = arm_gap("ZL", main_sets["ZL"])
    it_a, it_b, it_gap = arm_gap("IT", main_sets["IT"])
    h_a, h_b, h_gap = arm_gap("ZL", herbal_sets["ZL"])

    rng = np.random.Generator(np.random.PCG64(SEED))
    zl_folios = main_sets["ZL"]
    zl_labels = [headers[folio]["L"] for folio in zl_folios]
    zl_rates = [parsed["ZL"][folio]["rate_edy"] for folio in zl_folios]
    perm_ge = 0
    for _ in range(N_PERM):
        shuffled = fisher_yates(zl_labels, rng)
        if gap_from_labels(zl_rates, shuffled) >= zl_gap:
            perm_ge += 1
    perm_p = (1 + perm_ge) / (1 + N_PERM)

    boot = {}
    boot["ZL main"] = bootstrap_gaps(zl_a, zl_b, rng)
    boot["ZL herbal"] = bootstrap_gaps(h_a, h_b, rng)
    boot["IT main"] = bootstrap_gaps(it_a, it_b, rng)
    boot_ci = {name: (percentile(gaps, 2.5), percentile(gaps, 97.5)) for name, gaps in boot.items()}

    rows = parse_phext("Voynich.phext")
    crosswalk = index_crosswalk(rows)
    write_crosswalk("crosswalk.tsv", rows)
    write_folio_rates("folio-rates.tsv", headers, parsed)

    file_hashes = [
        (name, sha256(name))
        for name in ("ZL3b-n.txt", "IT2a-n.txt", "Voynich.phext")
    ]
    summary = build_summary(
        file_hashes,
        coverage,
        headers,
        parsed,
        main_sets,
        herbal_sets,
        perm_p,
        perm_ge,
        {"ZL main": zl_gap, "ZL herbal": h_gap, "IT main": it_gap},
        boot_ci,
        crosswalk,
    )
    sys.stdout.write(summary)


if __name__ == "__main__":
    main()
