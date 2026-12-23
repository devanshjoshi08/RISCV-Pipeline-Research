from pathlib import Path
from collections import defaultdict,Counter
import csv,sys
p=Path(__file__).resolve().parent/(sys.argv[1] if len(sys.argv)>1 else 'return.csv')
rows=defaultdict(list)
for r in csv.DictReader((p if p.exists() else p.with_suffix('.csv.tmp')).open()):
    n=r.pop('name');k=int(r.pop('depth'));rows[k].append((n,Counter({x:int(v) for x,v in r.items()})))
for k,rs in rows.items():
    all=sum((q for n,q in rs),Counter())
    print('depth',k,'per-KI',*(f'{key}={round(1000*all[key]/all["n"],4)}' for key in ['scalar','direct','any','fresh','miss','good','bad','plus','minus','coldgood','coldbad','liveplus','liveminus','missplus','producerMiss']))
    print('largest',sorted([(q['coldgood'],q['coldbad'],q['fresh'],q['any'],n) for n,q in rs],reverse=True)[:5])
