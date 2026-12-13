# Before the map

This note is the prediction, and it is the first commit on the branch. I, Shelly, read the locus lines of f4r, f4v, and f5r in both editions in order to name counts. I have not walked the block rule in code, and I have not written a coordinate.

The reason for the map is the round-2 finding. The published stakes put the IVTFF locus number in the line slot. The frame here counts the line inside the block.

## Frame

Quire.Folio.Side / Section.Language.Hand / Block.Line.Kind. Every value comes from the page's own header and its own body.

- Quire is `$Q` as a letter index, A = 1. Folio is the integer in the page id. Side is r = 1, v = 2.
- Section is `$I`, with T = 1, H = 2, A = 3, B = 4, P = 5, C = 6, S = 7, Z = 8. A missing section is 0.
- Language is `$L`: A = 1, B = 2, otherwise 0. Hand is the integer in `$H`. `@`, and any other non-integer, is 0.
- Kind: P0 = 1, any type that starts with L = 2, any other P = 3, C = 4, R = 5, anything else = 6.
- A locus opens a block when it is first on the page, when its position mark is not `+`, when its text contains `<%>`, or when the previous locus contains `<$>`. Line is the index inside that block, starting at 1.

A locus resists the frame when the block start is ambiguous, when a label has no block, when the header hand is `@`, when a header value the coordinate needs is missing, or when the type sits outside the kind list. An `@` inside a line of text is a glyph note, not a hand and not a new locus. A transcribed-string difference is not a frame disagreement.

## Prediction

These three sides are early herbal leaves. Each header I read is `$Q=A` `$I=H` `$L=A` `$H=1`. I expect every locus to be P0, kind 1, and every coordinate on a side to share one page prefix: f4r `1.4.1/2.1.1`, f4v `1.4.2/2.1.1`, f5r `1.5.1/2.1.1`.

Each page's own note says two paragraphs, and each page shows two `<%>` openings, the second of them on a `+` line after a `<$>`. I expect two blocks on every side, in both editions. The second block is the place the `<%>` clause earns its keep. Dropping it would glue each page into one block, against the note on the page. I do not expect to file those lines as resistant. The two signals agree: the previous line has closed, and the new line carries `<%>`.

| Side | Edition | Loci | Blocks |
|---|---|---:|---:|
| f4r | Zandbergen–Landini 3b | 13 | 2 |
| f4r | Takahashi 2a | 13 | 2 |
| f4v | Zandbergen–Landini 3b | 14 | 2 |
| f4v | Takahashi 2a | 14 | 2 |
| f5r | Zandbergen–Landini 3b | 7 | 2 |
| f5r | Takahashi 2a | 7 | 2 |

Block shape, the same in both editions. f4r: block 1 is locus lines 1–4, block 2 is 5–13. f4v: block 1 is 1–6, block 2 is 7–14. f5r: block 1 is 1–4, block 2 is 5–7.

I expect no frame disagreement. The locus ids, kinds, blocks, lines, and coordinates match across the editions. The strings do not. I already see f4r.2 carry `@163;` in Zandbergen–Landini and not in Takahashi, and f4r.11 read `she[o:a]r` against `sheyr`. Those stay out of the coordinate and out of `disagreements.tsv`.

I expect `resistant.tsv` to be empty. No label, no missing header field, no `@` hand, no type outside P0.

The count prediction misses if any cell in the table is wrong. The disagreement prediction misses if any locus differs between editions in existence, kind, block, line, or coordinate. A resistant locus I did not name is a miss of that clause, recorded beside the map.

Attack coordinate: PENDING (Shelly computes it by the Singular holographic merge).

— Shelly
