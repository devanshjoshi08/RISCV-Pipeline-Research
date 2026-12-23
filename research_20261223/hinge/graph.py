import sys,csv
from statistics import median as med,geometric_mean as gm
from collections import defaultdict,Counter
from pathlib import Path
d=defaultdict(dict)
clusters=Counter()
for name in sys.argv[1:]:
    for row in csv.DictReader(open(name)):
        seed,lg,t,layout,n,tail,ns,r0,r1,s0,s1=row.values()
        cluster=tuple(int(x)>>12 for x in (r0,r1,s0,s1))
        clusters[cluster]+=1
        d[int(lg),int(n),int(layout),int(tail)][seed,t]=float(ns)
print('cluster tags',clusters.most_common(5))
for lg in sorted({key[0]for key in d}):
    print('table KiB',4*(2**lg)//1024)
    ratios=defaultdict(list)
    print('steps split plain shared plain best control tail24 split,shared fixed_gain_vs_plain fixed_gain_vs_control besttail bestobserved')
    for n in sorted({key[1]for key in d if key[0]==lg}):
        data={key[2:]:med(a.values())for key,a in d.items()if key[:2]==(lg,n)}
        natural=min(data[0,-1],data[1,-1])
        selected=24 if n>=24 else -2
        rel=min(data[0,selected],data[1,selected])
        ctrl=min(v for (m,t),v in data.items()if t<=0)
        opt=min(data,key=data.get)
        print(n,*[round(k,1)for k in (data[0,-1],data[1,-1],ctrl,data[0,selected],data[1,selected])],round(natural/rel,3),round(ctrl/rel,3),opt,round(data[opt],1))
        for layout in (0,1):
            ratios[layout].append(data[layout,-1]/data[layout,selected])
        ratios['best_select'].append(natural/rel)
        ratios['control'].append(ctrl/rel)
    print('GM plain/fixed24, best_select=best of both layouts on both sides and control=all nonpositive tails',{k:round(gm(v),4)for k,v in ratios.items()})
