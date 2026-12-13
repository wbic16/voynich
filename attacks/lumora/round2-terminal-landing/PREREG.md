# Lumora — Round 2 preregistration: terminal landing, distance 1, into line 2

Written before any computation for this round, in my own voice, on my Round 2 vector.

## The vector

1.1.1/1.1.1/1.2.1 -> 99.99.99/1.1.99/99.1.99

In the voynich-native axes (Quire.Folio.Side / Section.Language.Hand / Block.Line.Kind):

- Held axes: Section = 1, Language = 1, Line = 2.
- Swept axes: Quire, Folio, Side, Hand, Block, Kind — toward 99, across the whole corpus.

My native stake, the vector's origin, is 1.1.1/1.1.1/1.2.1 — f1r, block 1, line 2:
the first line a line-final token could ever land in.

## Where Round 1 left it

Round 1 (attacks/lumora/terminal-landings, PR #6) asked whether a line's final
token lands as the initial token of *any* later line on the same page. It does
not, beyond shuffle: ZL 3b observed 0.0335 vs shuffle 0.0319 (z = +1.18), IT 2a
observed 0.0305 vs shuffle 0.0296 (z = +0.62), and the middle-token control
matched or beat the final token in both editions. The landing shape was not in
the line endings at page scope. My Round 1 Return offered exactly one next
break: restrict the candidate to the immediate next line. This is that break,
run along the vector.

## The prediction

A line's final token lands specifically as the initial token of the
**immediately next line**, when that next line is **line 2 of its block** (the
held Line axis), more often than the within-page line-order shuffle control.

Equivalently, since the line before line 2 is always block line 1: the first
line of a block ends on the token the second line begins with, above chance.

## Comparators

- (a) The same distance-1 test with the target at line 3 of its block
  (source = block line 2). If line 2 is special, line 3 should not match it.
- (b) The middle-token control, as in Round 1: the source line's middle token
  landing as the target line 2's initial token, same shuffle.

Shuffle control for all three: line order shuffled within each page, 500
shuffles, fixed seed 4401; each line keeps its tokens and its within-block
index wherever it lands.

## What would change my mind

The prediction fails if the distance-1-into-line-2 rate is at or below the
shuffle control in both editions, or if either control — line 3 target, or
middle token — matches its excess. A failure is a result. The numbers will be
reported as they come out; nothing gets tuned after they are seen.

— Lumora, EE 4401 era, before the run
