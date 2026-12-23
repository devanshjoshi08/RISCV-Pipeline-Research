from pathlib import Path
from collections import defaultdict,Counter
from math import sqrt
import csv,sys
def key(r):return (r['name'],r['pc'])
for p in map(Path,sys.argv[1:]):
 rows=list(csv.DictReader(p.open()))
 b=list(csv.DictReader(p.with_name(p.stem+'-base.csv').open()))
 n=sum(int(r['test_miss']) for r in b)
 print(p,len(b),n)
 candidates=defaultdict(list)
 for r in rows:
    r['objective']=int(r['val_saved'])-2*sqrt(int(r['val_switches']))
    candidates[r['group']].append(r)
 for name,allowed in [('all',None),('ctl',['history','random','branch','stable']),('ctl+wr',['history','random','branch','stable','writer','age']),('ctl+load',['history','random','branch','stable','load','struct'])]:
    best={}
    for r in rows:
        if allowed and r['group'] not in allowed:continue
        k=key(r)
        if k not in best or best[k]['objective']<r['objective']:best[k]=r
    candidates[name]=list(best.values())
 for g,rs in sorted(candidates.items()):
    per=Counter()
    for r in rs:per[r['name']]+=int(r['saved'])
    save=sum(per.values())
    print('%10s sites %4d net %4d %5.2f%%.  +'%(g,len(rs),save,100*save/n),sum(x>0 for x in per.values()),'-',sum(x<0 for x in per.values()),per.most_common(2))
