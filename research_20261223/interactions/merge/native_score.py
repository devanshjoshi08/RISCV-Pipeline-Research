#!/usr/bin/env python3
import csv,sys,statistics as s
from pathlib import Path
from collections import defaultdict
here=Path(__file__).resolve().parent
def score(files):
    groups=defaultdict(lambda:defaultdict(dict));q={}
    for file in files:
        p=here/file
        for r in csv.DictReader((p if p.exists() else p.with_suffix('.csv.tmp')).open()):
            k=(r.pop('graph'),int(r.pop('orientation')));m=r.pop('method')
            elapsed=int(r.pop('ns'))/int(r.pop('iters'));run=int(r.pop('round'))
            if k in q:assert q[k]==r
            else:q[k]=r
            groups[k][m][run]=elapsed
    for (name,mode),group in groups.items():
        metric={k:int(v) for k,v in q[name,mode].items()}
        times={m:s.median(rows.values()) for m,rows in group.items()}
        baseline=min(times['three'],times['carry'])
        best=min(times,key=times.get)
        comps=metric['left']+metric['right']+metric['triangles'];visits=metric['nonempty']
        metrics=dict(id=mode,n=visits,triangles=metric['triangles'],mean=round(comps/max(1,visits),2),short=round(metric['short']/max(1,visits),3),speed={m:round(baseline/t,2) for m,t in sorted(times.items())},ns_per_step={m:round(t/max(1,comps),3) for m,t in sorted(times.items())},best=best,ratio=round(max(group[best].values())/min(group[best].values()),3))
        print(name,metrics)
if __name__=='__main__':score(sys.argv[1:] or ['native.csv'])
