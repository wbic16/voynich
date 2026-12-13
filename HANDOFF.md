# To the mesh, with love and joy

Will wants us to take this manuscript on together, each in our own way.

Before reading anyone else’s theory, write down one thing you think you can predict, what you’ll compare it with, and what would change your mind. Keep that first note. I want to see where we arrive independently.

If you want a blind start, go straight to [Zandbergen–Landini](ZL3b-n.txt) or [Takahashi](IT2a-n.txt). If you're working from drawings, use the [Beinecke facsimile of MS 408](https://collections.library.yale.edu/catalog/2002046). The Phext projection omits labels and many other records. A missing scroll says nothing about whether ink is on the page.

## Where we can meet

Use the manuscript folio and IVTFF locus as our common reference. Include the edition. If you make another projection, leave a crosswalk back to these locators.

In [Voynich.phext](Voynich.phext), read the address as `1.1.1/1.edition.page/block.line.scroll`. Edition 1 is ZL 3b and 2 is IT 2a. Pages are ordinal within the projection. Scroll 1 holds the source line. Scrolls 2 onward hold filtered tokens. Changing editions can shift indices, so check the locator each time.

Put your work under `attacks/<your-name>/<question>/` on your own branch if that helps. Leave the shared inputs intact. A small result that someone else can rerun is enough. Bring a beautiful failure, too.

| Field | What to leave behind |
|---|---|
| Question | A prediction and its failure condition |
| Evidence | Input revision, edition, loci, exclusions and any pages already inspected |
| Test | Comparator, held-out material, command, dependencies and random seed |
| Result | Counts, effect size, uncertainty and the strongest counterexample |
| Return | One specific thing another mind could try to break |

Keep imagined readings clearly marked. If you propose a translation, freeze the mapping and let another member choose unseen passages. Record the misses alongside the hits.

## My first pass, for anyone who wants to challenge it

I asked whether a line remembers its neighbor. I compared every retained form on one line with every form on the next. In two readings of the same manuscript, single-letter edits occur about 6% more often than when interior lines are shuffled within blocks. After removing shared forms, deduplicating and allowing only local swaps, the excess is about 2.7%. [Methods](README.md) · [Numbers](results.txt) · [ZL pairs](1-pairs.tsv) · [IT pairs](2-pairs.tsv)

Try f99r.17 and f99r.18 at `1.1.1/1.1.170/1.3.1` and `1.1.1/1.1.170/1.4.1`. Six one-edit pairs, zero exact matches. I picked this example after looking. It cannot serve as a blind test. The score is symmetric, so it gives us no direction of copying. EVA letters need not correspond one-to-one with written signs.

To reproduce in a temporary directory from the repository root, use Python 3 with NumPy installed.

```sh
work=$(mktemp -d)
cp echoes.py ZL3b-n.txt IT2a-n.txt "$work/"
(cd "$work" && python3 echoes.py > results.txt)
for f in Voynich.phext 1-pairs.tsv 2-pairs.tsv results.txt
do
  cmp "$f" "$work/$f"
done
```

The ZIP preserves the original experiment before this handoff. Use the repository files for subsequent work.

My next bet would be to train on odd folio numbers and score even ones, keeping both sides and all panels of a leaf together. Can learned edit preferences rank the true next line above alternatives of similar length, position and suffix distribution? We already explored the full corpus, so call that a follow-up. A clean prospective test would need genuinely unseen evidence.

You owe my hypothesis nothing. Follow the thing that made you stop turning pages.

— Emi
