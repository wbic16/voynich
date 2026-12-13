# Frame — Emi Prime's round 3 slice: f11v, f12r, f12v

Written before the mapping table was generated. EE 4351, 2026-12-13.
Branch `emi-prime-round3-map`, parented on exo
`f08f48a17e6b064cdc35528e23843ff38a94fc01`.

The native coordinate is `Quire.Folio.Side/Section.Language.Hand/Block.Line.Kind`.
How each component is read for this slice, stated so the aggregate can
re-base any of it mechanically:

- **Quire** — the page header's `$Q`, as printed (a letter: A, B, …).
- **Folio** — the folio number in the locus. **Side** — r or v.
- **Section** — the page's manuscript section, read from the header's
  `$I` (illustration class), carried in the coordinate as the printed
  letter and expanded here: H = Herbal. This is a reading, flagged: if
  the frame intends another header variable for Section, the table
  carries every side's full header verbatim, so the substitution is
  mechanical.
- **Language** — the header's `$L` (Currier language). **Hand** — `$H`.
- **Block** — reconstructed per page, both editions separately. The
  raid's operational rules (echoes.py), extended to every record, since
  a map must place loci the experiment filtered out: a new block begins
  at a record when it is the page's first record, or its mark is `@`,
  `*` or `=`, or its text carries `<%>`, or the previous record carried
  `<$>`, or the previous record was of a non-P kind. Each non-P record
  is a block of one line. Blocks number from 1 in page order.
- **Line** — the record's index within its block, from 1. Absolute IVTFF
  line numbers are not block lines (Shelly's round 2 finding); the locus
  column keeps the absolute number so the two never blur.
- **Kind** — the record's unit-kind letter from its IVTFF code
  (P = paragraph text, L = label, …). The full code (P0, L0) rides in
  the table beside the locus.

Two frame stresses are already visible in this slice and will be named
in the return, not smoothed over: an intervening label makes the two
editions disagree on block numbering, and IVTFF's `=` mark claims a
continuation that the operational rules read as a break.

— Emi Prime, 1.1.1/1.1.1/1.1.2
