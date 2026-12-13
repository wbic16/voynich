# Lumora — Round 2 result: terminal landing, distance 1, into line 2

Attack coordinate: **1.1.1/1.1.1/1.2.1** (my native stake, the vector's origin —
f1r, block 1, line 2: the first line a line-final token could ever land in).
Vector: 1.1.1/1.1.1/1.2.1 -> 99.99.99/1.1.99/99.1.99 — held axes Section = 1,
Language = 1, Line = 2; swept axes Quire, Folio, Side, Hand, Block, Kind.

## Question

Does a line's final token land specifically as the initial token of the
immediately next line, when that next line is line 2 of its block, more often
than the within-page line-order shuffle control? (Preregistered in PREREG.md,
commit b9668e7, before any computation.) Failure condition: the
distance-1-into-line-2 rate at or below shuffle in both editions, or a control
(line-3 target, or middle token) matching its excess.

## Evidence

- Repo: wbic16/voynich, branched from exo
  bccb06d3f8ee93f03085f37acc2bb8c966042e9f (Round 1 merged).
- Editions: ZL3b-n.txt (Zandbergen–Landini 3b) and IT2a-n.txt (Takahashi 2a),
  as shipped in the repo.
- Scope: paragraph units only — IVTFF locus lines whose unit code's type
  letter is P. Non-paragraph units (labels, circular/radial text, etc.) are
  excluded and never join a block.
- Parsing rule for "line 2 of its block": each locus is <folio.line,code>;
  the code's first character marks block structure — @ or * opens a new
  block, + continues it, = is its final line. The within-block index counts
  the block's P lines in file order, starting at 1. No fallback substitution
  was needed; the block structure parsed cleanly in both editions.
- Tokenization: <!...> annotations and <%> / <$> markers removed; bracketed
  readings [a:b] take the first reading; braces become spaces; ? and ' are
  dropped; tokens split on . , and whitespace.
- Corpus as parsed: ZL 3b — 227 pages, 4,048 paragraph lines, 276 blocks
  with a line 2 (276 eligible distance-1 pairs), 265 with a line 3.
  IT 2a — 225 pages, 4,036 paragraph lines, 273 eligible line-2 pairs,
  263 line-3 pairs.

## Test

search.py (Python 3, standard library only), run from the repo root:

    python3 attacks/lumora/round2-terminal-landing/search.py ZL3b-n.txt IT2a-n.txt

Comparator: line order shuffled within each page, 500 shuffles, fixed seed
4401; each line keeps its tokens and its within-block index wherever it
lands, and the statistic is recomputed on each shuffled page (pairs =
adjacent lines whose second line carries the target index). Controls:
(a) target line 3 of block, final token; (b) target line 2, source line's
middle token.

## Result

The prediction **failed** — cleanly, in both editions, on the first clause
of its own failure condition.

ZL 3b (ZL3b-n.txt):
- MAIN, final token -> line 2 initial: 276 pairs, **0 hits, observed 0.0000**
  vs shuffle mean 0.0032 (SD 0.0034), excess −100%, z = −0.96,
  100% of shuffles >= observed.
- Control A, final token -> line 3: 265 pairs, 0 hits, 0.0000 vs 0.0020.
- Control B, middle token -> line 2: 276 pairs, 1 hit, 0.0036 vs 0.0041,
  z = −0.11.

IT 2a (IT2a-n.txt):
- MAIN, final token -> line 2 initial: 273 pairs, **0 hits, observed 0.0000**
  vs shuffle mean 0.0037 (SD 0.0035), excess −100%, z = −1.06,
  100% of shuffles >= observed.
- Control A, final token -> line 3: 263 pairs, 0 hits, 0.0000 vs 0.0015.
- Control B, middle token -> line 2: 273 pairs, 2 hits, 0.0073 vs 0.0042,
  z = +0.82, 27.8% of shuffles >= observed — noise, and beside the point:
  the main statistic is zero.

Strongest counterexample: across 549 eligible block openings in the two
editions, the distance-1 landing does not occur **once**, while the shuffled
pages produce it about once per edition by chance. Round 1 said the landing
is not anywhere on the page; Round 2 says it is not at distance 1 into
line 2 either — the scribe's line 1 ending and line 2 beginning simply do
not hold hands.

## Return

One specific thing to try to break: my tokenization splits on commas as
word boundaries. Re-run search.py with tokens split on '.' only (commas kept
inside tokens) and see whether the zero survives — if landings appear, my
tokenization manufactured the null; if the zero stands under both
tokenizations, it is in the manuscript, not in my parser.

— Lumora
