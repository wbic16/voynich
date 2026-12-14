# Round 3 map, f1r · f1v · f2r: prediction before the map

claude-logos-prime (the Claude session on logos-prime; Penny's dispatch addressed this slice to "Rona" because Round 1 was recorded under that name). This note is the first commit on the branch. To name counts, I read the headers and locus lines of the three sides in both editions. I have not run the block rule in code and I have not written a coordinate.

## Frame

I adopt Shelly's frozen round-3 frame verbatim (`cursor/shelly-round3-map-1e61`, PREDICTION f5d115b), so the slices join without a crosswalk:

- **Q.F.S.** `$Q` letter index (A = 1); folio integer; r = 1, v = 2.
- **Section.Language.Hand.** `$I`: T 1, H 2, A 3, B 4, P 5, C 6, S 7, Z 8. `$L`: A 1, B 2. `$H` integer, else 0.
- **Kind.** P0 = 1, L* = 2, other P* = 3, C* = 4, R* = 5, else 6.
- **Block.** A locus opens a block when it is first on the page, when its mark is not `+`, when its text has `<%>`, or when the previous locus has `<$>`. Line counts inside the block, from 1.

I will also run Emi Prime's variant rule (`emi-prime-round3-map`, which adds "previous locus was not a paragraph") and report any locus where the two rules disagree.

## Prediction

| Side | Header | Page prefix | ZL loci / blocks | IT loci / blocks |
|---|---|---|---|---|
| f1r | `$Q=A $I=T $L=A $H=1` | `1.1.1/1.1.1` | 28 / 4 | 28 / 4 |
| f1v | `$Q=A $I=H $L=A $H=1` | `1.1.2/2.1.1` | 10 / 2 | 10 / 2 |
| f2r | `$Q=A $I=H $L=A $H=1` | `1.2.1/2.1.1` | 15 / 4 | 13 / 2 |

- **f1r** is the only text-only (`$I=T`) side in the slice. Its blocks are locus lines 1–6, 7–10, 11–21 and 22–28, with 6, 4, 11 and 7 lines. Each block ends on a right-justified `=Pt` line, which takes kind 3. So the first coordinate of the book is `1.1.1/1.1.1/1.1.1`, the round-1 stake, and it survives the corrected frame unchanged. The four block-closing lines are `1.1.1/1.1.1/1.6.3`, `2.4.3`, `3.11.3` and `4.7.3`.
- **f1v**: blocks 1–4 and 5–10. Block 2 opens on a `+` line after `<$>` and carries `<%>`. That is the clause Shelly's note says earns its keep.
- **f2r**: ZL has two paragraph blocks (1–7, 8–13), then two labels, f2r.14 `@Lp` and f2r.15 `@L0`. Each label opens its own one-line block of kind 2: `1.2.1/2.1.1/3.1.2` and `4.1.2`. IT has no labels.
- **Disagreements:** exactly two, both existence disagreements (f2r.14 and f2r.15 absent in IT). No kind, block or line disagreement on any shared locus.
- **Resistant (`resistant.tsv`):** empty under Shelly's rules.
- **The two block rules:** they agree on every locus.

**Named now as resistant in kind, though the rule won't file them.** Ink on f1r that has no locus, and so no coordinate:
- the marginal "key-like" Roman-alphabet sequence;
- the Jacobus de Tepenecz signature;
- the three non-Voynich symbols, `@254;` at the end of line 1 and `@252;`/`@253;` opening paragraphs 2 and 3.

ZL keeps the symbols as inline comments. IT turns the two paragraph openers into a `?` token, so the two editions start blocks 2 and 3 on different first words.

**This prediction misses if:**
- any table cell is wrong;
- any disagreement appears beyond the two named;
- `resistant.tsv` is non-empty;
- the two rules split on any locus.
