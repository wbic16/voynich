#!/usr/bin/env python3
"""Currier language and hand split of Emi's strict line-echo test.

The one-edit predicate, the P0 block parser, and the local-swap null are
taken from echoes.py (Emi, repository root) so that file stays untouched.
Importing echoes.py would rerun her script and rewrite Voynich.phext, so
the functions are copied here with that attribution.

Strict variant, as in her second test: within each line, forms are
deduplicated; forms shared by the two lines are removed; the null swaps
interior lines only locally (a fair coin on positions 2–3, then 4–5, and
so on, leaving the first line, the last line, and any unpaired line
fixed). Blocks shorter than four lines are left out. One edit means one
insertion, deletion, or substitution.

Rates are one-edit token pairs per 10,000 cross-line token pairs, pooled
so longer lines weigh more. The excess is the observed rate minus the
mean null rate. The 95% interval is the observed rate minus the 97.5 and
2.5 percentiles of the null rates (NumPy's linear quantile, null draws
only). That interval includes zero exactly when the observed rate sits
inside the central 95% of the null.

Decision rules, fixed before the run:

- Within an edition the prediction held if Currier A's excess is smaller
  than Currier B's, A's interval includes zero, and B's interval lies
  entirely above zero.
- It failed if A's interval lies entirely above zero and overlaps B's
  interval (the mind-change condition in PREDICTION.md).
- Any other pattern is mixed. Both editions must hold for an overall
  hold. Both must meet the mind-change condition for an overall failure.
- The strongest counterexample page maximizes
  s * excess * sqrt(line pairs), where s is +1 for language A and -1 for
  language B. Positive scores oppose the prediction.
- Odd and even halves use the folio number in the page id. Recto, verso,
  and every panel of that leaf stay together. A half agrees when it
  meets the hold rule on its own.
- Hands are the $H values. $H=@ is not a hand. Illustration sections are
  the $I values. The secondary call uses only hand-by-section cells with
  at least 30 line pairs. It holds when some section separates two hands
  (disjoint excess intervals) and no hand is separated by its sections.
  It fails when some hand is separated by its sections and no section
  separates its hands. Both is mixed. Neither, or no such cell, is not
  resolved.

Seed 2130, the seed in echoes.py. Reported intervals use 9999 null draws.
A separate 4999-draw pass checks this port against results.txt.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SEED = 2130
N_CHECK = 4999
N_REPORT = 9999
MIN_CELL = 30

EDITIONS = (
    (1, "ZL", "Zandbergen–Landini 3b", "ZL3b-n.txt"),
    (2, "IT", "Takahashi 2a", "IT2a-n.txt"),
)

# Published strict and non-strict observed totals, and the strict null
# summary, from results.txt at c37aaba. Targets for the port, not inputs
# to the Currier split.
PUBLISHED = {
    "ZL": {
        "pages": 202,
        "blocks": 475,
        "lines": 3225,
        "loose": (1616, 5557, 170410),
        "strict": (0, 3675, 138596),
        "per_10k": (265.16, 258.31, 253.94, 262.52),
        "null_ge": 4,
    },
    "IT": {
        "pages": 202,
        "blocks": 478,
        "lines": 3215,
        "loose": (1662, 5678, 182800),
        "strict": (0, 3763, 149541),
        "per_10k": (251.64, 245.04, 240.94, 249.14),
        "null_ge": 3,
    },
}

ILLUSTRATION = {
    "H": "herbal",
    "A": "astronomical",
    "Z": "zodiac",
    "C": "cosmological",
    "B": "biological",
    "P": "pharmaceutical",
    "S": "stars",
    "T": "text",
}

P0_RE = re.compile(r"<(f\w+)\.([^,]+),([@+*])P0>\s*(.*)")
HEAD_RE = re.compile(r"<(f\w+)>\s*<!\s*(.*)>")
VAR_RE = re.compile(r"\$([A-Z])=(\S+)")
FOLIO_RE = re.compile(r"f(\d+)")
LOCUS_RE = re.compile(r"<([^,>]+)")
COMMENT_RE = re.compile(
    r"Currier'?s\s+language\s+([A-Za-z])(?:\s*,\s*hand\s+([0-9A-Za-z]+))?",
    re.IGNORECASE,
)


@functools.lru_cache(300000)
def near(a, b):
    """Copied from echoes.py. True when a and b differ by one edit."""
    if len(a) > len(b):
        return near(b, a)
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    return len(a) + 1 == len(b) and any(a == b[:i] + b[i + 1 :] for i in range(len(b)))


def words_of(text):
    """Copied from echoes.py. Lowercase ASCII forms of at least three letters."""
    clean = re.sub("<[^>]*>", "", text.replace("<->", "."))
    return [w for w in re.split("[.,]", clean) if re.fullmatch("[a-z]{3,}", w)]


def read_headers(path):
    """Page-header variables, plus the prose Currier note when one is present."""
    lines = path.read_text().splitlines()
    headers = {}
    duplicates = []
    for i, line in enumerate(lines):
        match = HEAD_RE.match(line)
        if not match:
            continue
        page, body = match.groups()
        variables = dict(VAR_RE.findall(body))
        comment_language = None
        comment_hand = None
        for follow in lines[i + 1 : i + 16]:
            if follow.startswith("<"):
                break
            note = COMMENT_RE.search(follow)
            if note:
                comment_language = note.group(1).upper()
                comment_hand = note.group(2)
                if comment_hand is not None:
                    comment_hand = comment_hand.upper()
                break
        if page in headers:
            duplicates.append(page)
            continue
        headers[page] = {
            "vars": variables,
            "comment_language": comment_language,
            "comment_hand": comment_hand,
        }
    return headers, duplicates


def parse_pages(path):
    """Emi's block parser. A non-selected record, a paragraph mark, or a new page starts a block."""
    pages = {}
    active = False
    for line in path.read_text().splitlines():
        if not line.startswith("<"):
            continue
        match = P0_RE.match(line)
        if not match:
            active = False
            continue
        page, _num, mark, text = match.groups()
        blocks = pages.setdefault(page, [])
        if not active or mark != "+" or "<%>" in text:
            blocks.append([])
        active = "<$>" not in text
        locus = LOCUS_RE.match(line).group(1)
        blocks[-1].append((locus, words_of(text)))
    return pages


def pair_matrix(block):
    """Strict comparison matrix. M[a, b] = (exact, one-edit, token pairs)."""
    n = len(block)
    matrix = np.zeros((n, n, 3), dtype=np.int64)
    for a in range(n):
        for b in range(a + 1, n):
            left = set(block[a][1]) - set(block[b][1])
            right = set(block[b][1]) - set(block[a][1])
            exact = sum(i == h for i in left for h in right)
            close = sum(near(i, h) for i in left for h in right)
            matrix[a, b] = matrix[b, a] = (exact, close, len(left) * len(right))
    return matrix


def loose_adjacent(block):
    """Observed non-strict adjacent totals, for the port check only."""
    exact = close = denom = 0
    for a in range(len(block) - 1):
        left, right = block[a][1], block[a + 1][1]
        exact += sum(i == h for i in left for h in right)
        close += sum(near(i, h) for i in left for h in right)
        denom += len(left) * len(right)
    return exact, close, denom


def local_swap_totals(matrix, rng, n_null):
    """Identity in row 0, then n_null local-swap draws. Same indexing as echoes.py."""
    n = matrix.shape[0]
    index = np.tile(np.arange(n), (n_null + 1, 1))
    for start in range(1, n - 2, 2):
        flip = rng.integers(2, size=n_null)
        index[1:, start] += flip
        index[1:, start + 1] -= flip
    chosen = matrix[index[:, :-1], index[:, 1:]]
    return chosen.sum(axis=1)


def load_edition(edition_number, code, label, filename):
    path = ROOT / filename
    headers, duplicates = read_headers(path)
    pages = parse_pages(path)
    if duplicates:
        raise SystemExit(f"{code}: duplicate page headers {duplicates}")

    page_rows = []
    matrices = []
    loose = np.zeros(3, dtype=np.int64)
    strict_obs = np.zeros(3, dtype=np.int64)
    n_blocks = 0
    n_lines = 0

    for page_index, (page, blocks) in enumerate(pages.items(), 1):
        meta = headers.get(page)
        variables = meta["vars"] if meta else {}
        language = variables.get("L")
        if language not in ("A", "B"):
            language = None
        hand_raw = variables.get("H")
        hand = hand_raw if hand_raw and hand_raw != "@" else None
        illustration = variables.get("I")
        folio_match = FOLIO_RE.match(page)
        folio = int(folio_match.group(1)) if folio_match else None
        row = {
            "edition_number": edition_number,
            "code": code,
            "label": label,
            "page": page,
            "folio": folio,
            "parity": None if folio is None else ("odd" if folio % 2 else "even"),
            "language": language,
            "hand": hand,
            "hand_raw": hand_raw,
            "illustration": illustration,
            "illustration_name": ILLUSTRATION.get(illustration, illustration or "missing"),
            "comment_language": meta["comment_language"] if meta else None,
            "comment_hand": meta["comment_hand"] if meta else None,
            "header_missing": meta is None,
            "blocks": 0,
            "lines": 0,
            "line_pairs": 0,
            "first_locus": None,
            "phext": None,
            "totals": None,
        }
        for block_index, block in enumerate(blocks, 1):
            n = len(block)
            if n < 4:
                continue
            n_blocks += 1
            n_lines += n
            row["blocks"] += 1
            row["lines"] += n
            row["line_pairs"] += n - 1
            if row["first_locus"] is None:
                row["first_locus"] = block[0][0]
                row["phext"] = f"1.1.1/1.{edition_number}.{page_index}/{block_index}.1.1"
            loose += loose_adjacent(block)
            matrix = pair_matrix(block)
            strict_obs += matrix[np.arange(n - 1), np.arange(1, n)].sum(axis=0)
            matrices.append(matrix)
        if row["blocks"]:
            page_rows.append(row)

    return {
        "code": code,
        "label": label,
        "edition_number": edition_number,
        "filename": filename,
        "pages_with_p0": len(pages),
        "blocks": n_blocks,
        "lines": n_lines,
        "loose": tuple(int(x) for x in loose),
        "strict_obs": tuple(int(x) for x in strict_obs),
        "page_rows": page_rows,
        "matrices": matrices,
        "unnumbered": [row["page"] for row in page_rows if row["folio"] is None],
        "no_language": [row["page"] for row in page_rows if row["language"] is None],
        "hand_at": [row["page"] for row in page_rows if row["hand_raw"] == "@"],
        "comment_disagree": [
            (row["page"], row["hand_raw"], row["comment_hand"])
            for row in page_rows
            if row["comment_hand"]
            and row["comment_hand"].isdigit()
            and row["hand_raw"] != row["comment_hand"]
        ],
    }


def apply_null(edition, n_null, seed):
    """One generator, file order, every eligible block. Then sum onto pages."""
    rng = np.random.default_rng(seed)
    pooled = np.zeros((n_null + 1, 3), dtype=np.int64)
    cursor = 0
    for row in edition["page_rows"]:
        total = np.zeros((n_null + 1, 3), dtype=np.int64)
        for _ in range(row["blocks"]):
            total += local_swap_totals(edition["matrices"][cursor], rng, n_null)
            cursor += 1
        row["totals"] = total
        pooled += total
    if cursor != len(edition["matrices"]):
        raise SystemExit(f"{edition['code']}: block cursor {cursor} != {len(edition['matrices'])}")
    return pooled


def summarize(rows, n_null):
    """Pool counts, then rates. Null draws with an empty denominator are dropped."""
    if not rows:
        return None
    total = np.zeros((n_null + 1, 3), dtype=np.int64)
    for row in rows:
        total += row["totals"]
    denom = total[:, 2].astype(np.float64)
    if denom[0] <= 0:
        return None
    near_counts = total[:, 1].astype(np.float64)
    rates = np.full(n_null + 1, np.nan)
    positive = denom > 0
    rates[positive] = 10000.0 * near_counts[positive] / denom[positive]
    observed = float(rates[0])
    null = rates[1:][positive[1:]]
    dropped = int(n_null - null.size)
    null_mean = float(null.mean())
    q_lo, q_hi = (float(x) for x in np.quantile(null, [0.025, 0.975]))
    excess = observed - null_mean
    ex_lo, ex_hi = observed - q_hi, observed - q_lo
    return {
        "blocks": sum(row["blocks"] for row in rows),
        "lines": sum(row["lines"] for row in rows),
        "line_pairs": sum(row["line_pairs"] for row in rows),
        "pages": len(rows),
        "token_pairs": int(total[0, 2]),
        "near_pairs": int(total[0, 1]),
        "exact_pairs": int(total[0, 0]),
        "obs": observed,
        "null_mean": null_mean,
        "null_lo": q_lo,
        "null_hi": q_hi,
        "excess": excess,
        "ex_lo": ex_lo,
        "ex_hi": ex_hi,
        "includes_zero": ex_lo <= 0 <= ex_hi,
        "above_zero": ex_lo > 0,
        "relative_pct": 100.0 * (observed / null_mean - 1.0) if null_mean else float("nan"),
        "upper_p": (1 + int(np.sum(null >= observed))) / (null.size + 1),
        "null_dropped": dropped,
        "folios": sorted({row["page"] for row in rows}),
    }


def intervals_overlap(left, right):
    return left["ex_lo"] <= right["ex_hi"] and right["ex_lo"] <= left["ex_hi"]


def intervals_disjoint(group):
    for i, left in enumerate(group):
        for right in group[i + 1 :]:
            if not intervals_overlap(left, right):
                return True
    return False


def edition_verdict(language_a, language_b):
    mind_change = language_a["above_zero"] and intervals_overlap(language_a, language_b)
    held = (
        language_a["excess"] < language_b["excess"]
        and language_a["includes_zero"]
        and language_b["above_zero"]
        and not mind_change
    )
    if held:
        return "held"
    if mind_change:
        return "failed"
    return "mixed"


def secondary_verdict(cells):
    """cells: list of (hand, illustration, stats) with line_pairs >= MIN_CELL."""
    by_section = {}
    by_hand = {}
    for hand, illustration, stats in cells:
        by_section.setdefault(illustration, []).append(stats)
        by_hand.setdefault(hand, []).append(stats)
    section_splits = any(intervals_disjoint(group) for group in by_section.values() if len(group) >= 2)
    hand_splits = any(intervals_disjoint(group) for group in by_hand.values() if len(group) >= 2)
    comparable = any(len(group) >= 2 for group in by_section.values()) or any(
        len(group) >= 2 for group in by_hand.values()
    )
    if not comparable:
        return "not resolved"
    if section_splits and not hand_splits:
        return "held"
    if hand_splits and not section_splits:
        return "failed"
    if section_splits and hand_splits:
        return "mixed"
    return "not resolved"


def contradiction_score(row, stats):
    sign = 1.0 if row["language"] == "A" else -1.0
    return sign * stats["excess"] * np.sqrt(stats["line_pairs"])


def fmt(stats):
    if stats is None:
        return "no eligible blocks"
    return (
        f"pages={stats['pages']} blocks={stats['blocks']} lines={stats['lines']} "
        f"line_pairs={stats['line_pairs']} token_pairs={stats['token_pairs']} "
        f"one_edit_pairs={stats['near_pairs']} exact_pairs={stats['exact_pairs']} "
        f"observed_per_10k={stats['obs']:.4f} null_mean_per_10k={stats['null_mean']:.4f} "
        f"excess_per_10k={stats['excess']:.4f} "
        f"excess_95=[{stats['ex_lo']:.4f}, {stats['ex_hi']:.4f}] "
        f"includes_zero={stats['includes_zero']} above_zero={stats['above_zero']} "
        f"relative_pct={stats['relative_pct']:.4f} upper_p={stats['upper_p']:.6f} "
        f"null_dropped={stats['null_dropped']}"
    )


def check_published(edition, pooled):
    code = edition["code"]
    target = PUBLISHED[code]
    problems = []
    if edition["pages_with_p0"] != target["pages"]:
        problems.append(f"pages {edition['pages_with_p0']} != {target['pages']}")
    if edition["blocks"] != target["blocks"]:
        problems.append(f"blocks {edition['blocks']} != {target['blocks']}")
    if edition["lines"] != target["lines"]:
        problems.append(f"lines {edition['lines']} != {target['lines']}")
    if edition["loose"] != target["loose"]:
        problems.append(f"loose observed {edition['loose']} != {target['loose']}")
    if edition["strict_obs"] != target["strict"]:
        problems.append(f"strict observed {edition['strict_obs']} != {target['strict']}")
    rates = 10000.0 * pooled[:, 1] / pooled[:, 2]
    observed = round(float(rates[0]), 2)
    null = rates[1:]
    mean = round(float(null.mean()), 2)
    q_lo, q_hi = (float(x) for x in np.quantile(null, [0.025, 0.975]).round(2))
    got = (observed, mean, q_lo, q_hi)
    if got != target["per_10k"]:
        problems.append(f"strict null summary {got} != {target['per_10k']}")
    ge = int(np.sum(null >= rates[0]))
    if ge != target["null_ge"]:
        problems.append(f"null draws >= observed {ge} != {target['null_ge']}")
    identity = tuple(int(x) for x in pooled[0])
    if identity != target["strict"]:
        problems.append(f"pooled identity {identity} != {target['strict']}")
    return problems


def group_rows(rows, key):
    groups = {}
    for row in rows:
        groups.setdefault(key(row), []).append(row)
    return groups


def emit_group(lines, title, rows, n_null, key):
    groups = group_rows(rows, key)
    for name in sorted(groups, key=lambda item: (item is None, str(item))):
        stats = summarize(groups[name], n_null)
        label = "missing" if name is None else name
        lines.append(f"{title}\t{label}\t{fmt(stats)}")
        yield name, stats, groups[name]


def write_report(editions, check_notes):
    lines = []
    lines.append(f"seed={SEED} check_draws={N_CHECK} report_draws={N_REPORT} min_cell_line_pairs={MIN_CELL}")
    lines.append("method=Emi strict local-swap permutation; excess interval = observed minus null percentiles")
    lines.append("units=one-edit token pairs per 10000 cross-line token pairs")
    for note in check_notes:
        lines.append(note)

    verdicts = {}
    secondaries = {}
    for edition in editions:
        code = edition["code"]
        n_null = N_REPORT
        rows = edition["page_rows"]
        lines.append(f"EDITION\t{code}\t{edition['label']}\tfile={edition['filename']}")
        lines.append(
            f"SCOPE\t{code}\tpages_with_P0={edition['pages_with_p0']} "
            f"eligible_blocks={edition['blocks']} eligible_lines={edition['lines']} "
            f"strict_observed_exact_near_denom={edition['strict_obs']}"
        )
        lines.append(
            f"EXCLUSION\t{code}\tno_language_pages_with_eligible_blocks="
            + ",".join(edition["no_language"])
        )
        lines.append(f"EXCLUSION\t{code}\thand_at_pages=" + ",".join(edition["hand_at"]))
        lines.append(f"EXCLUSION\t{code}\tunnumbered_pages=" + ",".join(edition["unnumbered"]))
        disagree = edition["comment_disagree"]
        shown = ",".join(f"{page}:$H={raw}/note={note}" for page, raw, note in disagree[:12])
        lines.append(f"NOTE\t{code}\tprose_hand_disagrees_with_$H={len(disagree)}\t{shown}")

        by_language = group_rows(rows, lambda row: row["language"])
        language_stats = {}
        for language in ("A", "B"):
            stats = summarize(by_language.get(language, []), n_null)
            language_stats[language] = stats
            lines.append(f"LANGUAGE\t{code}\t{language}\t{fmt(stats)}")
        other = [row for row in rows if row["language"] is None]
        lines.append(f"LANGUAGE\t{code}\tunlabeled\t{fmt(summarize(other, n_null))}")
        verdicts[code] = edition_verdict(language_stats["A"], language_stats["B"])
        lines.append(
            f"VERDICT\t{code}\t{verdicts[code]}\t"
            f"mind_change={language_stats['A']['above_zero'] and intervals_overlap(language_stats['A'], language_stats['B'])}\t"
            f"intervals_overlap={intervals_overlap(language_stats['A'], language_stats['B'])}"
        )

        for parity in ("odd", "even"):
            half = [row for row in rows if row["parity"] == parity]
            half_stats = {}
            for language in ("A", "B"):
                stats = summarize([row for row in half if row["language"] == language], n_null)
                half_stats[language] = stats
                lines.append(f"HALF\t{code}\t{parity}\t{language}\t{fmt(stats)}")
            if half_stats["A"] is None or half_stats["B"] is None:
                half_verdict = "mixed"
            else:
                half_verdict = edition_verdict(half_stats["A"], half_stats["B"])
            lines.append(f"HALF_VERDICT\t{code}\t{parity}\t{half_verdict}")

        lines.append(f"HAND_HEADER\t{code}")
        for name, stats, _members in emit_group(
            lines, f"HAND\t{code}", [row for row in rows if row["hand"]], n_null, lambda row: row["hand"]
        ):
            pass
        lines.append(f"ILLUSTRATION_HEADER\t{code}")
        for name, stats, _members in emit_group(
            lines,
            f"ILLUSTRATION\t{code}",
            rows,
            n_null,
            lambda row: f"{row['illustration'] or 'missing'}:{row['illustration_name']}",
        ):
            pass

        # Printed cells keep language so a mixed hand-and-section can be seen.
        # The secondary call pools each hand-by-section, language included,
        # and only then asks whether hands or sections come apart.
        hand_ill = group_rows(
            [row for row in rows if row["hand"] and row["illustration"]],
            lambda row: (row["hand"], row["illustration"], row["illustration_name"], row["language"]),
        )
        for key in sorted(hand_ill, key=lambda item: (item[0], item[1], item[3] or "")):
            stats = summarize(hand_ill[key], n_null)
            hand, illustration, ill_name, language = key
            lines.append(
                f"CELL\t{code}\thand={hand}\tillustration={illustration}:{ill_name}\t"
                f"language={language or 'unlabeled'}\t{fmt(stats)}"
            )
        pooled_cells = []
        hand_section = group_rows(
            [row for row in rows if row["hand"] and row["illustration"]],
            lambda row: (row["hand"], row["illustration"]),
        )
        for key in sorted(hand_section):
            stats = summarize(hand_section[key], n_null)
            if stats is None or stats["line_pairs"] < MIN_CELL:
                continue
            pooled_cells.append((key[0], key[1], stats))
        secondaries[code] = secondary_verdict(pooled_cells)
        lines.append(f"SECONDARY\t{code}\t{secondaries[code]}\tmin_line_pairs={MIN_CELL}")
        for language in ("A", "B"):
            within = []
            scoped = group_rows(
                [
                    row
                    for row in rows
                    if row["hand"] and row["illustration"] and row["language"] == language
                ],
                lambda row: (row["hand"], row["illustration"]),
            )
            for key in sorted(scoped):
                stats = summarize(scoped[key], n_null)
                if stats is None or stats["line_pairs"] < MIN_CELL:
                    continue
                within.append((key[0], key[1], stats))
            lines.append(
                f"SECONDARY_WITHIN\t{code}\t{language}\t{secondary_verdict(within)}\t"
                f"cells={len(within)}"
            )

        scored = []
        for row in rows:
            if row["language"] not in ("A", "B"):
                continue
            stats = summarize([row], n_null)
            if stats is None:
                continue
            score = contradiction_score(row, stats)
            scored.append((score, row, stats))
        scored.sort(key=lambda item: item[0], reverse=True)
        for rank, (score, row, stats) in enumerate(scored[:8], 1):
            lines.append(
                f"COUNTEREXAMPLE\t{code}\trank={rank}\tscore={score:.4f}\t"
                f"page={row['page']}\tlocus={row['first_locus']}\tphext={row['phext']}\t"
                f"language={row['language']}\thand={row['hand_raw']}\t"
                f"illustration={row['illustration']}:{row['illustration_name']}\t"
                f"folio_number={row['folio']}\t{fmt(stats)}"
            )

    overall = "held" if all(v == "held" for v in verdicts.values()) else (
        "failed" if all(v == "failed" for v in verdicts.values()) else "mixed"
    )
    lines.append(
        "OVERALL\t"
        + " ".join(f"{code}={verdicts[code]}" for code in verdicts)
        + f" prediction={overall}"
    )
    lines.append(
        "SECONDARY_OVERALL\t" + " ".join(f"{code}={secondaries[code]}" for code in secondaries)
    )
    text = "\n".join(lines) + "\n"
    (HERE / "run.txt").write_text(text)
    print(text, end="")
    return overall


def main():
    print("parsing both editions and building strict matrices", file=sys.stderr)
    loaded = [load_edition(*spec) for spec in EDITIONS]
    for edition in loaded:
        print(
            f"{edition['code']}: pages={edition['pages_with_p0']} blocks={edition['blocks']} "
            f"lines={edition['lines']} strict_obs={edition['strict_obs']} loose={edition['loose']}",
            file=sys.stderr,
        )

    print(f"reproduction check, {N_CHECK} local swaps, seed {SEED}", file=sys.stderr)
    check_notes = []
    for edition in loaded:
        pooled = apply_null(edition, N_CHECK, SEED)
        problems = check_published(edition, pooled)
        if problems:
            for problem in problems:
                check_notes.append(f"CHECK\t{edition['code']}\tFAIL\t{problem}")
            raise SystemExit("port does not match results.txt:\n" + "\n".join(problems))
        check_notes.append(
            f"CHECK\t{edition['code']}\tPASS\tobserved totals and N={N_CHECK} strict null match results.txt"
        )

    print(f"reported split, {N_REPORT} local swaps, seed {SEED}", file=sys.stderr)
    for edition in loaded:
        apply_null(edition, N_REPORT, SEED)
    # Drop the matrices before the report so a later reader sees that the
    # null was applied once, in file order, and then only summed.
    for edition in loaded:
        edition["matrices"] = []
    write_report(loaded, check_notes)


if __name__ == "__main__":
    main()
