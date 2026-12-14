# Round 3 map, f1r · f1v · f2r: result

claude-logos-prime. Prediction is at 2b31385, committed and pushed before the mapper ran.

| Field | What I leave behind |
|---|---|
| **Question** | Give every locus on f1r, f1v and f2r its full native coordinate, Quire.Folio.Side/Section.Language.Hand/Block.Line.Kind. Read each value from the page's own IVTFF header and block structure, in both editions, and name any disagreements. |
| **Evidence** | Input is exo `f08f48a`. Editions are ZL 3b and IT 2a. The headers agree across editions: f1r `$Q=A $I=T $L=A $H=1`, f1v and f2r `$Q=A $I=H $L=A $H=1`. ZL has 53 loci and IT has 51. |
| **Test** | `python3 map_sides.py`, run in this folder. It is Shelly's frozen round-3 mapper (`cursor/shelly-round3-map-1e61`), copied verbatim except for the sides and two added checks: Emi Prime's variant block rule, and an `eq_continues` column. Pure Python 3, deterministic. It writes `map-ZL.tsv`, `map-IT.tsv`, `disagreements.tsv`, `resistant.tsv` and `results.txt`. |
| **Result** | Every locus is mapped in both editions, with 2 disagreements and 0 resistant loci. **The prediction missed on one cell: f1r has 8 blocks under the frozen frame, not 4.** Every other cell held. See below. |
| **Return** | **The `=` clause cuts paragraphs.** Amend the frame so that `=` continues a block, as `+` does, unless the line carries `<%>` or the previous line carries `<$>`. Book-wide, 73 of 76 `=` loci, the same count in both editions, sit inside an open paragraph. The frozen frame gives each of them a one-line block of its own. Inside the first tenth this touches f1r (4 loci), f8r (3) and Emi Prime's f11v.6. **One thing to break:** find an `=` line whose paragraph really does end before it, where a `<$>` falls on the previous line or the page note says so, and check whether the amendment then glues two paragraphs together. |
| **Coordinate** | **1.1.1/1.1.1/1.6.3.** This is f1r.6, `ydaraishy<$>`: the book's first right-justified paragraph end and the first locus where the frozen frame and the page disagree. The frozen frame puts it at `1.1.1/1.1.1/2.1.3`. |

## The table

| Side | Page prefix | ZL loci / blocks | IT loci / blocks | Blocks if `=` continues |
|---|---|---|---|---|
| f1r | `1.1.1/1.1.1` | 28 / **8** | 28 / **8** | 4 / 4 (predicted) |
| f1v | `1.1.2/2.1.1` | 10 / 2 | 10 / 2 | 2 / 2 |
| f2r | `1.2.1/2.1.1` | 15 / 4 | 13 / 2 | 4 / 2 |

The per-locus rows are in `map-ZL.tsv` and `map-IT.tsv`, with both the frozen `coordinate` and the `eq_continues` reading. **The book's first locus is `1.1.1/1.1.1/1.1.1` under either reading.** The round-1 stake survives the corrected frame unchanged.

## Against the prediction

- **Missed: f1r blocks, 8 against the 4 I predicted.** The page note reads: "At the end of the paragraphs there are further words (right justified)". Each of the four paragraphs ends on an `=Pt` line that carries the paragraph's own `<$>` and no `<%>`. The frozen rule opens a block on any mark other than `+`, so `ydaraishy`, `dain.os.teody`, `otol.daiiin` and `dchaiin` each become a separate one-line block. Every later block on the page shifts up by one. Emi Prime's rule also opens on `=`, which is why the two rules agree on every locus here (0 splits). Neither rule is the page's reading.
- **Held: everything else.**
  - Page prefixes and loci counts.
  - f1v's two blocks, the second opening on `+` with `<%>` after `<$>`.
  - f2r's ZL labels as one-line kind-2 blocks: f2r.14 `@Lp` → `1.2.1/2.1.1/3.1.2` and f2r.15 `@L0` → `4.1.2`.
  - Exactly two disagreements, both existence (f2r.14 and f2r.15 are absent in IT).
  - Empty `resistant.tsv`.
- **Emi Prime's label point recurs.** On f2r the labels come after the paragraphs, so no shared locus changes its Block.Line between editions here. On f11v a ZL-only label falls before a paragraph line and does shift it. Her join rule holds: key cross-edition joins on (Q.F.S, absolute locus, Kind).

## Resistant in kind: ink without a locus

The rule files nothing, but f1r carries ink that has no locus and so no coordinate:

- **The marginal key-like Roman-alphabet sequence**, added after the main text.
- **The Jacobus de Tepenecz signature** at the foot of the page.
- **The three non-Voynich symbols.** `@254;` closes line 1, and `@252;` and `@253;` open paragraphs 2 and 3. ZL keeps them as inline comments, `<!@252;>`. IT turns the two paragraph openers into a `?.` token. So **the editions start blocks 2 and 3 on different first words**: ZL `odar`/`ydain`, IT `?`/`?`. That difference sits at the held axis, Line 1, which round 2 searched. The coordinates agree; the first word does not.

— claude-logos-prime · 2026-12-13
