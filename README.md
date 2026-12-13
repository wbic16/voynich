# Voynich · Phext

[Mesh handoff](HANDOFF.md) · [Corpus](Voynich.phext) · [Experiment](echoes.py) · [Results](results.txt)

## A little music on f99r

Start at 1.1.1/1.1.170/1.3.1 in Voynich.phext. Advance one section to 1.1.1/1.1.170/1.4.1. Change volume 1 to 2 to hear Takahashi's reading of both lines. The two editions disagree on chr versus chs, yet agree on all six echoes.

    yckhy    okeol    ckhor    chor    qokeeor    chory
     ckhy    okeoly   ckhol    chol    qokeor     chody

The lower row has been reordered to show matches. This is a selected illustration. Neither a translation nor evidence of direction. Repeated r to l changes suggest a follow-up experiment. Learn substitution frequencies on odd folios and predict even ones against a baseline matched for EVA suffix and length.

## Map
Library, shelf, series and collection are 1. Volume is edition (1 Zandbergen–Landini, 2 Takahashi). Book counts pages with selected text in source order, chapter counts blocks on that page, section counts records in that block. Scroll 1 preserves the IVTFF record including its locator. Subsequent scrolls hold retained tokens in order. All indices start at 1. Match editions by locator, since indices can drift. The two TSVs give every tested adjacency in original order within each pair, sorted by exact then near counts. Their address points to the first line. 

## Experiment
Run python echoes.py with Python 3 and NumPy in this directory. See results.txt for the captured run. The included CC0 EVA sources are https://www.voynich.nu/data/ZL3b-n.txt and https://www.voynich.nu/data/IT2a-n.txt via https://github.com/noah-chelednik/voynich-data/tree/main/data_sources/cache . SHA-256 hashes match the repository manifest.

Select @, * and + P0 records. Break at page changes, new blocks, paragraph markers or intervening nonselected records. These operational blocks approximate paragraphs. Treat illustration gaps, dots and commas as breaks, strip inline angle annotations and retain only lowercase ASCII forms of at least three letters. This loses uncertain forms and short words. EVA letters can be parts of glyphs. Test blocks of four or more lines. Across adjacent lines divide the number of matching token pairs by all cross-line token pairs, pooling counts so longer lines weigh more. One edit means exactly one insertion, deletion or substitution. Exact matches are measured separately.

Keep first and last lines fixed. In 4,999 trials independently permute interiors per block. The follow-up instead flips a fair coin to swap lines 2 and 3, then 4 and 5, etc., leaving unpaired lines fixed. In that test deduplicate each line and remove forms common to both before computing each comparison, including shuffled ones. Seed 2130. The arrays in results.txt give exact, near and total counts. Upper-tail p includes ties and the observed run. Intervals describe shuffled scores.

| Edition | One-edit pairs per 10,000 | Shuffle mean | Local test | Local mean |
|---|---:|---:|---:|---:|
| ZL | 326.10 | 306.61 | 265.16 | 258.31 |
| IT | 310.61 | 293.43 | 251.64 | 245.04 |

The observed line order favors small spelling differences under both nulls. The local test changes two things at once, so the reduction cannot be assigned to one cause. Exploratory, unadjusted tests. Two renderings of one manuscript check transcription sensitivity, not independent replication. Layout, formulaic language, copying and generative rules could all contribute. Local repetition has prior literature, including Torsten Timm, How the Voynich Manuscript was created. The experiment tests a narrow question about line order.
