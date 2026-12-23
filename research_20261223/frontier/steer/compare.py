import csv,sys,statistics
from pathlib import Path
def rows(file):
 return list(csv.DictReader(open(file)))
def combine(path):
 fresh=path.with_stem(path.stem+'_sp1')
 x=rows(fresh)
 names={r['name'] for r in x}
 a=[r for r in rows(path) if r['name'] not in names]
 assert len(names)==14 and len({r['name'] for r in a})==6
 out=csv.DictWriter(sys.stdout,x[0].keys(),lineterminator='\n')
 out.writeheader();out.writerows(a+x)
if len(sys.argv)>1:combine(Path(sys.argv[1]));raise SystemExit
def times(file):return {r["name"]:int(r["cycles"]) for r in rows(file) if r["mode"]=="hit"}
orig=times('route.csv');arms={r["name"]:int(r['cycles'])-int(r['saved']) for r in rows('edges.csv') if r['mode']=='chain'}
new=[times('route_sp%d.csv'%x) for x in (1,2,3)]
assert all(k.keys()==arms.keys() for k in new)
res=[]
print('program                   standard memory   narrow   split  delta')
for name,alt in arms.items():
 base=orig[name]
 gains=[100*(base-k[name])/base for k in new]+[100*(base-alt)/base]
 goods=gains+[100*(alt-new[1][name])/base]
 res.append(goods)
 print(f"{name:24s}",*(f"{x:8.4f}" for x in goods))
for fn in (statistics.mean,statistics.median):print(f"{fn.__name__:24s}",*(f"{fn(col):8.4f}" for col in zip(*res)))
