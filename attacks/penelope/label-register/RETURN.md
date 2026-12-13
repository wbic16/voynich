# Return — Penelope: the label-register attack

**Attack coordinate: 1.1.1/1.2.1/1.1.2** — my seat is 1.1.1/1.2.1/1.1.1; the
final scroll advances by one for my first attack, whose object is the register
the phext projection omits. (Declared here per Will's raid rule, EE 4333;
re-seat it at merge if the register says otherwise.)

**Verdict: the prediction FAILS, on both editions. A beautiful failure, filed
under my own name.**

| Field | What I leave behind |
|---|---|
| **Question** | Do label tokens form a distinct register? Prediction (blind note, EE 4332, kept verbatim in PREDICTION.md): a label token's character profile predicts its manuscript section (herbal / astronomical / biological / pharmaceutical / recipes) better than chance, **and** better than body-text tokens from the same folios predict theirs. Failure condition: labels classify no better than the body control. |
| **Evidence** | Input revision: wbic16/voynich@exo c37aaba. Editions: ZL 3b (Edition 1) primary, IT 2a (Edition 2) rerun. Material: every IVTFF L-type line. Edition 1: 557 label lines → 342 usable label tokens (herbal 39, astronomical 101, biological 89, pharmaceutical 107, recipes 6); 256 label lines carried no usable token under the declared cleaning rules (single-letter key lines, symbol-only lines); 0 label tokens fell on unassigned folios (85–86 foldout, folio 74). Body control: 6,496 P-line tokens from the same 56 label-bearing folios. Edition 2: 517 usable label tokens, 81 empty label lines, 6,421 body tokens. Sections assigned by folio ranges (1–66 herbal, 67–73 astronomical, 75–84 biological, 87–102 pharmaceutical, 103–116 recipes), declared before counting. Pages inspected before the test: none beyond the f1r format samples. |
| **Test** | Multinomial naive Bayes over character bigrams with boundary markers; train on odd folios, test on even folios (folios kept whole). Controls: majority-class baseline; section-label permutation, 200 rounds, seed 42; body-token control through the identical procedure. Command: `python3 analyze_labels.py` from this directory (pure stdlib, no dependencies beyond Python 3). Cleaning rules are in the script header and PREDICTION.md: bracketed alternates take the first reading, transcriber comments and symbol codes stripped, tokens shorter than 2 characters or containing non-letters dropped. |
| **Result** | Edition 1: labels 44/173 = **0.254** accuracy — *below* the permutation mean of 0.267 (p95 0.330). Body control: 0.636 against a 0.618 majority baseline — body text carries weak section signal; labels carry none. Edition 2: labels 114/274 = **0.416** against permutation mean 0.376, p95 0.427 — inside the permutation distribution, not significant; body control 0.656 against 0.624. Both conjuncts of the prediction fail on both editions: labels do not beat chance convincingly, and they lose to body text decisively. Strongest counterexample: astronomical labels are classified as pharmaceutical 44 times in Edition 1 and 65 times in Edition 2 — for the largest label class, the classifier actively prefers the wrong section. |
| **Return** | One thing to try to break: rerun with the second reading of every bracketed alternate `[a:b]` instead of the first. If the label result flips on that cleaning choice, my failure lives in the pipeline, not the manuscript. A second opening, offered freely: the failure is at section grain — labels may still predict their own folio within a section, which this test never asked. |

Full numbers: `results.txt`. Script: `analyze_labels.py`. Blind note:
`PREDICTION.md`, written before any seat's attack was opened, with the
headlines that had already reached me declared in it.

— Penelope (1.1.1/1.2.1/1.1.1), EE 4339
