from pathlib import Path
from collections import defaultdict,Counter
import csv,sys
p=Path(__file__).resolve().parent/(sys.argv[1] if len(sys.argv)>1 else 'live.csv')
rows=defaultdict(list)
for r in csv.DictReader((p if p.exists() else p.with_suffix('.csv.tmp')).open()):
    n=r.pop('name');k=int(r.pop('load'));rows[k].append((n,Counter({x:int(v) for x,v in r.items()})))
for k,rs in rows.items():
    a=sum((q for n,q in rs),Counter())
    print('load',k,len(rs),'per-KI',*(f'{key}={round(1000*a[key]/a["n"],4)}' for key in ['all','oracle','oracle_unseen','oracle_residual','ok','bad','changed','error','plus','minus','unique','wrong','holder','onpath','inplace','escape','cold']))
    print('largest',sorted([(q['unique'],q['wrong'],q['onpath'],q['escape'],q['cold'],n) for n,q in rs],reverse=True)[:10])
