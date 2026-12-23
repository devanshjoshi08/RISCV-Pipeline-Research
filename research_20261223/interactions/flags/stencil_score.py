import csv
from pathlib import Path
base=Path(__file__).resolve().parent
with (base/'stencil.csv').open()as f:q=[{k:v if k in ('name','mode','scheme')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
for n in sorted({r['name']for r in q}):
    print(n)
    print('scheme cycles gainPF matched full partial gainOld gainData joint jointCost rev over20')
    results={}
    for r in q:
        if r['name']==n:results.setdefault(r['scheme'],{})[r['mode']]=r
    print('base account',results['none']['both'])
    ref=results['none']['ref']['cycles']
    for s,items in results.items():
        a=items['ref'];z=items['both'];cycles=a['cycles']
        assert not a['bad']and not a['whole']and not a['liveout']
        assert items['whole']['cycles']==items['old']['cycles']
        rate=lambda c:round((1-c/cycles)*100,4)
        print(s,cycles,round((1-cycles/ref)*100,2),a['matched'],a['hit'],a['partial'],*[rate(items[m]['cycles'])for m in ('old','data','both','cost','reverse')],z['over20'])
