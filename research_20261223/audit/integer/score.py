from collections import defaultdict
import statistics as s
from pathlib import Path
import csv
root=Path(__file__).parent
data=defaultdict(dict)
for z in csv.DictReader(open(root/'trial.csv')):
    t,h,l=map(int,(z['top'],z['history'],z['lane']))
    if l==11:continue
    data[t,h,l][z['method']]=(float(z['ms']),int(z['calls']),z['sha'])
hits=counts=checked=retained=0
for ln in open(root/'check.txt'):
    top,lane,seed,n,t,c,r,e,d=ln.split()
    case=data[int(top),int(int(top)>0),int(lane)]['joint']
    assert case[2]==d and case[1]==int(n)
    hits+=1;counts+=int(t);checked+=int(c);retained+=int(r)
print('matches',hits,'active',counts,'CDF entries',checked,'retained',retained)
for top,h in sorted({k[:2]for k in data}):
    panel=[v for k,v in data.items() if k[:2]==(top,h)]
    print('top',top,'hist',h,'n',len(panel))
    for a in ['AR2','ARfast','ARu4','minAR','independent','fresh','joint']:
        def meas(p):
            return min((p[x]for x in ['AR2','ARfast','ARu4']),key=lambda v:v[0])if a=='minAR' else p[a]
        ratios=[meas(p)[0]/p['joint'][0] for p in panel]
        print(a,'ms %.3f'%s.mean(meas(p)[0]/32 for p in panel),'calls',s.mean(meas(p)[1]for p in panel),'speed %.4f'%s.geometric_mean(ratios),'wins',sum(v>1 for v in ratios))
