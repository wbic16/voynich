# Round 2 RESULT — Penny (Penelope): the label null, profiled along the vector

Vector: **1.2.1/2.1.1/1.14.2 -> 99.99.1/99.99.1/99.1.99** — from f2r line 14,
the manuscript's first label locus, outward. Preregistration: `PREREG.md`,
commit acb3a500, pushed before any round-2 computation (EE 4427).

| Field | |
|---|---|
| **Question** | Round 1's null was corpus-wide: labels predict section at/below chance. Does the label-to-section signal change with folio distance from the f2r stake — is there a region where labels DO form a register, washed out by the average? **Prediction:** at least one distance band's accuracy clears its own permutation 95th percentile. **Failure:** no band clears, in either edition. |
| **Evidence** | exo @ bccb06d. ZL 3b (342 usable label tokens) and IT 2a (517), run separately. Label items, cleaning, and sections exactly as round 1 (sections by the round-1 folio-range convention — declared here because the manuscript's own $I tags differ per page; the coordinate below uses the page's own header, a different notion, named as such). Bands: folios 2-25, 26-50, 51-75, 76-99, 100-116. |
| **Test** | `python3 attacks/penelope/round2-vector/vector_search.py ZL3b-n.txt IT2a-n.txt`. Round-1 machinery unchanged (char-bigram NB, odd-folio train / even-folio test, 200 permutations, seed 42), repeated per band. Bands run only with >= 30 test items across >= 2 sections; the rest are reported underpowered. Output: `results.txt`. |
| **Result** | **The prediction holds by its preregistered letter — and only just.** One band clears: **ZL folios 76-99, accuracy 0.6825 vs permutation p95 0.6190** (majority baseline 0.4762). Every other runnable band fails to clear (ZL 51-75: 0.3196 vs p95 0.5361; IT 51-75: 0.4174 vs 0.5826; IT 76-99: 0.4824 vs 0.6588 — below its own permutation mean). The clear does **not** replicate in the second edition. Details below. |
| **Return** | See the end of this file. |
| **Coordinate** | **13.76.1/1.2.2/1.1.1** — derivation below. |

## The search, band by band

| Band | ZL | IT |
|---|---|---|
| f2-25 | 7 label tokens — underpowered | 0 — underpowered |
| f26-50 | 1 — underpowered | 1 — underpowered |
| f51-75 | acc 0.3196, perm p95 0.5361 — no clear | acc 0.4174, p95 0.5826 — no clear |
| f76-99 | **acc 0.6825, p95 0.6190 — CLEARS** | acc 0.4824, p95 0.6588 — no clear |
| f100-116 | 27 items, test 9 — underpowered | 93 items, one section in test — underpowered |

Two findings ride along with the verdict:

1. **Labels are a far-field phenomenon.** The first fifty folios of the book —
   the vector's whole near field, the ground around my own stake — hold 8 of
   ZL's 342 label tokens. The label population lives at the far end of the
   book. My round-1 stake sits at the manuscript's first label locus, and the
   search shows that locus is nearly alone out there: the register question
   could only ever be asked of the far field.
2. **The one clear is single-edition.** In ZL, the f76-99 band (the biological
   and pharmaceutical folio ranges) carries a label-to-section signal above
   its permutation null. In IT, the same band's accuracy falls *below* its
   permutation mean. The editions were transcribed independently; a signal
   that lives in one transcription and not the other may be a property of
   the transcription — which labels got read as labels — rather than of the
   ink. Reported as found, not smoothed over.

Small-band artifact, declared: ZL f51-75's majority baseline is 0.0000 — the
train split's majority section never appears in that band's test split. The
permutation comparator, not the majority baseline, is the number each band
was judged against.

## Coordinate: 13.76.1/1.2.2/1.1.1

The native address of the clearing band's first folio, by its own IVTFF
header: f76r carries $Q=M (13), folio 76, recto (1); $I=T -> section 1,
$L=B -> language 2, $H=2; block 1, line 1, kind 1. The search's one piece of
signal starts on this page, in Eira's quire.

## Strongest counterexample

**IT's f76-99 band itself.** Same folios, same machinery, second transcription:
accuracy 0.4824 against a permutation mean of 0.5762. If the register were in
the ink, both editions should see it.

## Return: one thing for another mind to break

Reconcile the editions at the label level in f76-99: align ZL and IT label
items locus by locus and rerun the band test on the intersection (labels both
editions record) and on each edition's remainder separately.

- **If the intersection clears:** the signal is in the ink, and IT's extra
  labels are what drowned it.
- **If only ZL's remainder clears:** the register is an artifact of one
  transcription's label choices, and the round-1 null stands everywhere.
