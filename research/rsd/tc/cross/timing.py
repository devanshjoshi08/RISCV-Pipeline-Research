"""Compute paired time sensitivity given a shared critical path in picoseconds."""
from pathlib import Path
import math,csv,sys,statistics
from collections import defaultdict
root=Path(__file__).resolve().parent
def table(filename):
    with (root/filename).open() as file:yield from csv.DictReader(file)
routes={}
for layout in ['layout','wires']:
    for row in table(layout+'/paired.csv'):
        if row['stage']!='final' or row['corner']!='typical':continue
        mode={'window':'repeat','literal':'literalE','tag':'tag'}[row['design']]
        key=mode,row['seed']
        pair=float(row['raw_ps']),float(row['variant_ps'])
        assert routes.setdefault(key,pair)==pair
assert len(routes)==9
data=defaultdict(dict)
for folder in ['window','route']:
    for r in table(folder+'/results.csv'):
        k=r['group'],r['program']
        c=int(r['cycles'])
        assert data[k].setdefault(r['mode'],c)==c
assert len(data)==68
out=csv.writer(sys.stdout,lineterminator='\n')
points=[0,1050,1075,1100,1125,1150,1250,1500,1800]
out.writerow(['group','mode','seed','raw_ps','variant_ps','equal_period_cycle_pct','allowable_period_pct']+['time_pct_shared_'+str(s) for s in points])
for g,n in [('old45',45),('new9',9),('eight',8),('long',6)]:
    for (m,seed),(r,v) in sorted(routes.items()):
        ratios=[z[m]/z['exit'] for (group,p),z in data.items() if group==g]
        assert len(ratios)==n
        ratio=math.exp(statistics.mean(math.log(q) for q in ratios))
        def pct(x):return round(100*(x-1),7)
        costs=[pct(ratio*max(v,t)/max(r,t)) for t in points]
        assert costs[-1]==pct(ratio)
        out.writerow([g,m,seed,r,v,pct(ratio),pct(1/ratio),*costs])
