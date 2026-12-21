"""Summarize paired windows by category and repeat the same omission analysis for every policy."""
from pathlib import Path
import csv,io,sys,math
from collections import Counter,defaultdict
d=Path(__file__).resolve().parent
assert sys.argv[1:] in [[],['--write']]
rows=[]
def pair(folder,challenger,base):
    tables=defaultdict(Counter)
    for r in csv.DictReader((d/folder/'runs.csv').open()):
        label=r['mode'] if folder=='overrides' else r['policy']
        if label in (base,challenger):
            tables[label,r['category']].update(cycles=int(r['cycles']),misses=int(r['misses']),n=1)
    groups=sorted({g for p,g in tables})
    assert len(groups)==6 and len(tables)==12 and all(v['n']==2 for v in tables.values())
    for omit in ['none']+groups:
        kept=[g for g in groups if g!=omit]
        a=[tables[challenger,g] for g in kept]
        b=[tables[base,g] for g in kept]
        ratios=[x['cycles']/y['cycles'] for x,y in zip(a,b)]
        cycles=sum(x['cycles']-y['cycles'] for x,y in zip(a,b))
        misses=sum(x['misses']-y['misses'] for x,y in zip(a,b))
        rows.append(dict(experiment=folder,policy=challenger,baseline=base,omit=omit,cycles=cycles,misses=misses,
                         pooled_pct=round(100*cycles/sum(y['cycles'] for y in b),6),
                         geomean_pct=round(100*math.expm1(sum(map(math.log,ratios))/len(ratios)),6),
                         faster=sum(r<1 for r in ratios),tied=sum(r==1 for r in ratios)))
pair('cost/equal','cost','count')
pair('overrides','persistent','stock')
for p in ['full','intermediate','miss','duration','net']:pair('steering','weighted',p)
for p in ['miss','duration','net']:pair('steering',p,'full')
s=io.StringIO()
w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
w.writeheader();w.writerows(rows)
target=d/'sensitivity.csv'
if sys.argv[1:]:target.write_text(s.getvalue())
else:assert s.getvalue()==target.read_text()
print('Paired group and leave-one-category-out contrasts',len(rows))
