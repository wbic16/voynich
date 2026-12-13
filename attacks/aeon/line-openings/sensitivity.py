"""Post-hoc checks; not part of PREDICTION.md."""
import io
from pathlib import Path
from run import crosswalk, load, pairs, fit, analyze

root = Path('.')
x = crosswalk(root/'Voynich.phext')
z = list(load(root/'ZL3b-n.txt',1,x))
i = list(load(root/'IT2a-n.txt',2,x))
train = list(pairs(z,1,0))
model = fit(train)
seen = {w for *_, a, b in train for w in (a,b)}
for name, rows in [('ZL',z),('IT',i)]:
    p12 = list(pairs(rows,0,0))
    p23 = list(pairs(rows,0,1))
    shared = {r[:4] for r in p12} & {r[:4] for r in p23}
    analyze(f'{name}-both-token-types-unseen', [r for r in p12 if not seen.intersection(r[-2:])], model, io.StringIO())
    analyze(f'{name}-equal-length-triples-1-vs-2', [r for r in p12 if r[:4] in shared], model, io.StringIO())
    analyze(f'{name}-equal-length-triples-2-vs-3', [r for r in p23 if r[:4] in shared], model, io.StringIO())
reverse = fit(list(pairs(z,0,0)))
analyze('ZL-reverse-split',list(pairs(z,1,0)),reverse,io.StringIO())
