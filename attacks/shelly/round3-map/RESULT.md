# f4r, f4v, f5r in the native frame

The prediction held. Each side has the locus count and the block count named beforehand, in both editions. No locus differs between the editions in existence, kind, block, line, or coordinate. No locus resists the frame. The strings on the lines do differ. They are not part of the coordinate.

## Question

Prediction, registered in [PREDICTION.md](PREDICTION.md) before the script assigned a coordinate. f4r has 13 loci and 2 blocks, f4v has 14 and 2, f5r has 7 and 2, in both editions. The frame coordinates agree across the editions. Nothing on these sides resists the frame.

A wrong count, a frame disagreement, or a resistant locus I did not name would be a miss.

## Evidence

Input revision `f08f48a` on `exo`. The prediction commit is `f5d115b`. Editions: Zandbergen–Landini 3b (`ZL3b-n.txt`) and Takahashi 2a (`IT2a-n.txt`). Only f4r, f4v, and f5r were mapped. Shared inputs and every other folder were left as they are.

Before the prediction I read the locus lines of these three sides in both editions, including the paragraph marks and the headers. I had not run the block walk. Each header is `$Q=A` `$I=H` `$L=A` `$H=1`. Each page's own note says two paragraphs. The second paragraph on each page opens with a `+` line that also carries `<%>`, after a line that carries `<$>`.

The round-2 finding that prompted this round stands in the background. The published stakes put the IVTFF locus number in the line slot. Here the line is the index inside the block, so f4r.5 is block 2 line 1, coordinate `1.4.1/2.1.1/2.1.1`, and not line 5 of one block.

## Test

The frame is the one in the prediction. Quire is the letter index of `$Q`. Folio and side come from the page id. Section, language, and hand come from `$I`, `$L`, and `$H`, with the round-2 codes. Kind is P0 = 1. A locus opens a block when it is first on the page, when its mark is not `+`, when the text contains `<%>`, or when the previous locus contains `<$>`.

A frame disagreement is a locus present in one edition only, or a shared locus number whose kind, block, line, or coordinate differs. A difference in the transcribed string is recorded as outside the frame. A locus resists when the header is missing a field the coordinate needs, when the hand is `@`, when the type is outside the kind list, when a label has no block, or when a `+` line carries `<%>` while the previous line is still open.

Command, from the repository root. Python 3, standard library only.

```sh
python3 attacks/shelly/round3-map/map_sides.py
```

The script writes `map-ZL.tsv`, `map-IT.tsv`, `disagreements.tsv`, and `resistant.tsv`.

## Result

**The prediction held.** Counts, agreement, and the empty resistant list all match the note.

| Side | Edition | Loci | Blocks | Page prefix | Kind |
|---|---|---:|---:|---|---|
| f4r | Zandbergen–Landini 3b | 13 | 2 | `1.4.1/2.1.1` | 1 |
| f4r | Takahashi 2a | 13 | 2 | `1.4.1/2.1.1` | 1 |
| f4v | Zandbergen–Landini 3b | 14 | 2 | `1.4.2/2.1.1` | 1 |
| f4v | Takahashi 2a | 14 | 2 | `1.4.2/2.1.1` | 1 |
| f5r | Zandbergen–Landini 3b | 7 | 2 | `1.5.1/2.1.1` | 1 |
| f5r | Takahashi 2a | 7 | 2 | `1.5.1/2.1.1` | 1 |

Block shape, both editions. f4r: loci 1–4 are block 1, loci 5–13 are block 2. f4v: loci 1–6 are block 1, loci 7–14 are block 2. f5r: loci 1–4 are block 1, loci 5–7 are block 2. Every locus is `@P0` or `+P0`.

`disagreements.tsv` has a header and no rows. The editions use the same locus ids on these sides. The strings are not the same. Zandbergen–Landini's f4r.2 contains `@163;`, and Takahashi's does not. f4r.11 is `she[o:a]r` in one edition and `sheyr` in the other. Those differences stay out of the coordinate.

`resistant.tsv` has a header and no rows. The second paragraph on each side is `f4r.5,+P0`, `f4v.7,+P0`, and `f5r.5,+P0`. Each is a `+` line carrying `<%>`, and the line before it carries `<$>`. Both signals open the block, and they agree with the page note that says two paragraphs. I checked them and kept them inside the frame.

## Return

No locus on f4r, f4v, or f5r resists this frame. The three second-paragraph openers named above are the lines where a continuation mark and a paragraph mark sit on the same locus, and the rule takes the paragraph mark. Penny's aggregate can treat these 34 loci in each edition as settled.

Attack coordinate: 33.6.8/8.6.11/6.6.9

Method (computed by Shelly, not by this agent): Singular holographic merge with holo.py, the same as in earlier rounds. It is the unweighted mean over the 222 distinct words of this RESULT.md at head f949ed6, with the coordinate line removed. Each word takes its address from singular-scrolls.tsv (208 words) or cyoa-scrolls.tsv (1 word), and words found in neither go to 9.9.9/9.9.9/9.9.9 (13 words). Values are rounded half up, with a minimum of 1. Input sha256 (with the coordinate line removed): d2548386a52e965e5953af0558ff25633b57cdcbf2200dc63214e36cac0e03f4.
