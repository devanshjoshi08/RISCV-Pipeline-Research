from pathlib import Path
from collections import Counter,defaultdict
import csv,sys
base=Path(__file__).resolve().parent
def summary(file):
    p=base/file
    if not p.exists():p=base/(file+'.tmp')
    data=defaultdict(dict);agg=defaultdict(Counter)
    competitor={r['name']:r for r in csv.DictReader((base.parents[1]/'branches/predicate-cbp0_0-64.csv').open()) if r['group']=='all' and r['mode']=='pc'}
    for row in csv.DictReader(p.open()):
        k=row.pop('name');mode=row.pop('mode')
        z=Counter({key:int(v) for key,v in row.items()})
        data[k][mode]=z;agg[mode].update(z)
        if mode=='all' and k in competitor:
            assert all(z[a]==int(competitor[k][b]) for a,b in [('wrong','base'),('total','total')]),(k,z,competitor[k])
    for k,q in data.items():
        print(k,*[q[t]['wrong'] for t in ['all','dual','direct','class','dyneq','dynorder','dynmask','newquery']], 'dyneq',*[q['dyneq'][k] for k in ['both','oldhit','store','store_bad','fresh','miss_equal','early']])
    for k,z in agg.items():
        print(k,round(z['wrong']*1000/z['n'],4),*[f'{key}={z[key]}' for key in ['total','wrong','both','oldhit','store','store_bad','fresh','miss_equal','early','lose']])
if __name__=='__main__':summary(sys.argv[1] if len(sys.argv)>1 else 'screen.csv')
