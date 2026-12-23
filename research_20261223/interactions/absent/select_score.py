import csv,sys,statistics as s
from collections import Counter,defaultdict
from pathlib import Path
base=Path(__file__).resolve().parent
p=base/(sys.argv[1] if len(sys.argv)>1 else 'select.csv')
prior={r['name']:r for name in ('screen.csv','extra.csv') for r in csv.DictReader((base/name).open()) if r['mode']=='all'}
d=defaultdict(dict)
for r in csv.DictReader((p if p.exists() else p.with_suffix('.csv.tmp')).open()):
    n=r.pop('name');mode=r.pop('mode');d[n][mode]=Counter({k:int(v) for k,v in r.items()})
    if n in prior:
        assert int(prior[n]['total'])==d[n][mode]['branch'] and int(prior[n]['wrong'])==d[n][mode]['errors']
if not d:sys.exit(0)
total=sum((q['ref'] for q in d.values()),Counter())
print('samples',len(d),*(f'{key}/KI={round(total[key]*1000/total["n"],5)}' for key in ['cc','cc_value','two_equal','ready_late','ccwait','sourcewait']))
for m in next(iter(d.values())):
    if m=='ref':continue
    ref='ref' if m=='move' else 'move'
    z=sorted((100*(q[ref]['cycles']/q[m]['cycles']-1),name) for name,q in d.items())
    print(m,'mean',round(s.mean(v for v,_ in z),4),'median',round(s.median(v for v,_ in z),4),'max',[(name,round(v,3)) for v,name in z[-4:]])
