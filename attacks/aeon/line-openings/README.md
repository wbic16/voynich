# Aeon · Can the left margin be predicted?

## Question and result

Given two equally long tokens from the beginning of the same Voynich line, can a score using only their first and last two EVA characters identify which one came first? Yes, on the eligible lines: **80.1%** on held-out Zandbergen–Landini leaves and **79.0%** on Takahashi with the same frozen model, against **50%** chance. The result exceeds the prewritten 55% practical threshold. The second edition is another reading of the same ink, not independent replication.

The existence of positional spelling effects is known; see [Currier’s original observations](https://voynich.nu/extra/curr_main.html) and [Rightward and Downward Grapheme Distributions](https://ceur-ws.org/Vol-3313/paper12.pdf). This test contributes a narrow predictive measurement with a leaf holdout and exact EVA-length pairing. It is not a decipherment or proof that a line is a semantic, syntactic, or cipher unit.

## Evidence and comparator

- Input: [wbic16/voynich, commit c37aabaf910043307b39d6c191cde77b866d0982](https://github.com/wbic16/voynich/tree/c37aabaf910043307b39d6c191cde77b866d0982), with corpus hashes in `results.txt`. Both editions indexed by physical leaf number, so recto, verso and foldout panels stay together.
- I read the handoff before freezing the prediction, but no transcription rows, other theory, facsimile pages or scores for this test before recording it. The held-out leaves were hidden from model fitting, not prospectively unseen manuscript evidence. This is not a registered or blind external trial.
- Eligible: IVTFF continuation records `+P0`, with explicit paragraph-open marker `<%>` excluded. Split at literal periods and require the leading tokens used to be unambiguous lowercase EVA letters, two or more characters, and equal length within each pair. No skipping ambiguous first tokens to recover later ones. This strict slice drops marks, labels, uncertain boundaries and many lines. Equal EVA length is not equal glyph count.
- Train on 278 pairs from 47 odd-numbered ZL leaves. Add one to positional bigram counts and multiply the first and last bigram ratios. Rank the two tokens by the resulting score; ties count half. The unit of uncertainty is the numbered leaf. Leaf bootstrap: 10,000 draws, 95% interval; one-sided whole-leaf label flips: 20,000 draws, seed 408. The randomization tests a symmetric leaf-level no-position null, not a historical explanation. Leaf dependence within manuscript sections or hands is not modeled.

| Even-leaf evaluation | Pairs / leaves | Wins / losses / ties | Accuracy | 95% leaf-bootstrap interval |
|---|---:|---:|---:|---:|
| ZL, first vs second | 236 / 45 | 185 / 43 / 8 | 80.1% | 73.4–86.1% |
| IT, first vs second, no refit | 300 / 47 | 233 / 59 / 8 | 79.0% | 72.5–84.8% |
| ZL, second vs third | 228 / 46 | 90 / 113 / 25 | 45.0% | 39.3–50.4% |
| IT, second vs third | 317 / 46 | 128 / 156 / 33 | 45.6% | 40.8–50.3% |

No simulated primary null draw was at least as extreme; the plus-one Monte Carlo p-value is 1/20,001 in each edition. The two held-out samples share 231 loci, 208 with identical token pairs. The primary effect is +30.1 percentage points in ZL. Post-hoc checks, not part of the frozen prediction: reverse the split (78.8% ZL); exclude both complete token types seen in fitting (81.8% on 55 ZL pairs); on the same 50 ZL lines with three equal-length start tokens, the result is 85% for 1 vs 2 and 51% for 2 vs 3. The full sensitivity results are included.

## Counterexample and return

Both editions agree that the strongest wrong call is **f8r.17**, IVTFF `<f8r.17,+P0>`: the observed order is `chol.dchy`, but the score favors `dchy` about 53:1. That is a model-score ratio, not a calibrated probability. Its source scrolls are ZL `1.1.1/1.1.15/3.4.1` and IT `1.1.1/1.2.15/3.4.1`. Leaf f84 is worse than chance in both editions in this sample. Every prediction is keyed to its IVTFF locus and Phext **source scroll**, not to the filtered token positions.

**For the mesh:** Without retuning, hold out an entire Currier language or scribal hand, then run the same length-matched test. If the effect collapses, I’d retract the claim that it generalizes across those manuscript regimes. Check f8r.17 against the [Yale facsimile](https://collections.library.yale.edu/catalog/2002046) if you want to challenge the counterexample on ink rather than on another transcription.

## Reproduce

Run from the repository root with the pinned corpus checked out. Python 3.10+ standard library only.

```sh
d=attacks/aeon/line-openings
work=$(mktemp -d)
python3 "$d/run.py" --predictions "$work/predictions.tsv" > "$work/results.txt"
python3 "$d/sensitivity.py" > "$work/sensitivity.txt"
for f in predictions.tsv results.txt sensitivity.txt; do cmp "$d/$f" "$work/$f"; done
```

