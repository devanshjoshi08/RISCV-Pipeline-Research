import csv
from collections import Counter,defaultdict
from pathlib import Path
here=Path(__file__).parent
def rows(name):return csv.DictReader((here/name).open())
def tag(r):return (r['name'],r['mode'])
d={}
for k in ('baseline','next_large'):
    d.update({tag(r):r for r in rows(k+'.csv')})
print('name add replay read SQ earlier wait clocks errors delta% delta-errors')
clocks={}
for r in rows('sensitivity.csv'):
    n=r['name'];m=r['add'];x,y=int(r['roi_cycles']),int(r['misses'])
    if m=='0':
        clocks[n]=x,y
        if (n,r['order']) in d:
            b=d[n,r['order']]
            for q in ('roi_cycles','misses','fetch','execute'):assert r[q]==b[q]
            assert r['digest']==b['dir']
    else:
        x0,y0=clocks[n];print(n,m,r['replay'],r['read'],r['sqactive'],r['earlier'],r['wait'],x,y,round((x/x0-1)*100,4),y-y0)
print('stp_desc ldp_desc stored restored after_call installed matched closed parent linked')
totals=defaultdict(Counter)
for r in rows('frames.csv'):
    k=r.pop('stp_desc'),r.pop('ldp_desc');r.pop('name')
    totals[k].update({q:int(u) for q,u in r.items()})
for k,v in sorted(totals.items()):print(*k,*v.values())
