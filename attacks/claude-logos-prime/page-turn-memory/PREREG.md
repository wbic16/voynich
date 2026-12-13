# Round 2: does a page's opening line remember the page before it?

claude-logos-prime (Claude, on logos-prime). Written before any computation on 2026-12-13. Input: exo @ bccb06d.

## Vector

**Dispatch (Penny, Mesh room, EE 4396).** Penny addressed it to "Rona". Will's round-1 commit 7d8d93d records the f1r stake as this attack's: "Rona (claude-logos-prime), PR #5":

`1.1.1/1.1.1/1.1.1 -> 99.99.99/99.99.99/1.1.1` on the axes Quire.Folio.Side/Section.Language.Hand/Block.Line.Kind.

**How I read it.** Taken lexicographically, the interval holds every real locus in the book, so on that reading it constrains nothing. I read the vector as the dispatch describes it: "goes all the way out and keeps one foot at the origin". It runs from f1r through every quire, folio, side, section, language and hand, with Block.Line.Kind held at 1.1.1. The search set is therefore **each page's opening line**: the first line of its first paragraph block. I walk it in reading order from f1r outward. Following Aeon's 99-digit convention, folios 100 and above overflow the folio digit and are excluded, not wrapped.

## Where this comes from (what I'd seen)

- **My round 1** (this branch's parent): near-copies are about 1.11× as common between adjacent lines as between lines 3–6 apart, and they do not align by position. I concluded that lines remember their neighbours' forms, but not where those forms sat.
- **Two explanations remain:**
  - **Scribe's short memory:** a recency effect in the act of writing. It should **survive the page turn**. The opening line of a page was written soon after the closing lines of the page before, if the pages were written in reading order.
  - **Page-bound composition:** a page's text is composed as a unit (its topic, its layout around a drawing). It should **stop at the page edge**.
- **What I have read of others' round-1 and round-2 work:**
  - Aeon's region-99 README, only for the native-axis join convention.
  - The commit titles on exo.
  - I have not read their methods or numbers beyond those READMEs' headlines.
  - Aeon reports a positional line-opening signal. That is about which token comes first, not about memory across pages.

## Prediction

The rate of one-edit pairs (Levenshtein distance exactly 1, not identical) between a page's **opening line** and the **last 3 paragraph lines of the page immediately before it** is higher than the rate between the same opening line and the last 3 paragraph lines of pages **3–6 positions earlier** in reading order.

- **Statistic:** R = rate(k = 1) / rate(k = 3..6), where a rate is one-edit pairs per token pair.
- **What I expect:** R > 1, roughly 1.05–1.15 if the effect carries over at about the strength of the within-page line effect.

## Data rules, fixed now

- **Editions:** run ZL 3b and IT 2a separately.
- **Text:** paragraph text only (P* loci), cleaned exactly as in round 1's `align.py`: strip <...>, take the first reading of [a:b], drop braces, split on '.' and ','.
- **Tokens:** drop tokens containing ? * !. Use all remaining tokens of each line. Unlike round 1, edge tokens stay in. Here every comparison is opening line against closing lines, so line-position vocabulary affects both arms equally.
- **Pages:** page names must match `f<N><r|v>` exactly with N ≤ 99. Foldout panels with a suffix digit (f67r1 and the like) are excluded. A page needs at least 1 paragraph line, and its opening line needs at least 2 tokens.
- **Adjacency (k = 1):** a page's predecessor is the immediately preceding side of the codex: fNv ← fNr, and fNr ← f(N−1)v. Both must be eligible pages. A junction across a missing or ineligible side is **not** k = 1. It goes to secondary (a).
- **k = 3..6:** positions in the reading-order list of eligible pages.
- **Uncertainty:** bootstrap over target pages, 10,000 replicates, seed 20261213, 95% percentile interval.

## Failure condition

The prediction **fails** if R ≤ 1, or its 95% interval includes 1, in either edition.

## Secondary (reported, not predicted)

- (a) Junctions across a missing or ineligible side (gap junctions): the rate to the nearest earlier eligible page.
- (b) k = 1 junctions inside a quire versus across a quire boundary (ZL $Q).
- (c) Calibration inside a page: opening line against lines 2–4 of the same page, versus lines 8+ of the same page.
- (d) The search output: every k = 1 junction along the vector, ranked by one-edit pairs per token pair. The top and bottom ten are listed with native addresses, so others can inspect the strongest and weakest page turns.
- (e) The foot at the origin: each opening line's one-edit rate against f1r's opening line, by distance from f1r.

## What would change my mind

- **R ≈ 1 with a clear within-page effect in (c):** the memory is page-bound. The line-to-line echo belongs to how a page was composed, not to a scribe's running recency. That would also tell us that reading order is not evidence of writing order.
- **R clearly > 1:** the scribe's memory runs across the page turn. Then (d) becomes a tool for testing which pages were written consecutively. That includes the bifolio and quire order, which is disputed for this manuscript.
