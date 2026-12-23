import sys,csv
from collections import defaultdict
runs=defaultdict(dict)
for f in sys.argv[1:]:
 for r in csv.DictReader(open(f)):
    n,p,c,v,m=[r.pop(k) for k in 'name predictor crack multi mode'.split()]
    a=runs[n,c,v,p];assert a.setdefault(m,r)==r
print('name crack multi predictor pair loads stores split cycles errors delta-cycles% delta-errors direction timing')
for (n,c,v,p),a in runs.items():
 if '0' not in a:continue
 b=a['0']
 for k,r in sorted(a.items()):
    for key in 'pairloads pairstores split instructions cond loads'.split():assert b[key]==r[key],(key,r[k])
    print(n,c,v,p,k,*(r[f] for f in 'pairloads pairstores split roi_cycles misses'.split()),round((int(r['roi_cycles'])/int(b['roi_cycles'])-1)*100,3),int(r['misses'])-int(b['misses']),int(r['dir']==b['dir']),int((r['execute'],r['fetch'])==(b['execute'],b['fetch'])))
for (n,c,v,p),a in runs.items():
 if p!='pip' or (n,c,v,'large') not in runs:continue
 b=runs[n,c,v,'large']
 for k in ['0','1','2']:
    if k in a and k in b:print('PIP-LARGE',n,c,v,k,*[int(a[k][field])-int(b[k][field]) for field in ['roi_cycles','misses']])
