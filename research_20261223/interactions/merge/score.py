#!/usr/bin/env python3
from collections import defaultdict,Counter
from pathlib import Path
import csv,sys
here=Path(__file__).resolve().parent
def group(name,suite=''):
    if name.startswith(('GMS-','gms.')):
        stem=name.split('.soc')[0].split('gms.')[1]
        if stem in ['triangle_count','k_clique_count_set_based','k_clique_star_list','maximal_clique_enum_bron_kerbosch']:return stem
        return 'other_GMS'
    return name.split('-')[0] if suite=='graph' else suite
def rows(file):
    p=here/file
    if not p.exists():p=here/(file+'.tmp')
    for r in csv.DictReader(p.open()):
        n,s=r.pop('name'),r.pop('suite')
        yield n,group(n,s),Counter({k:int(v,0) for k,v in r.items()})
def pct(a,b,n=2):return round(100*a/max(b,1),n)
def score(q):
    m=q['miss']+q['miss2'];n=q['events']
    return dict(mpki=round(1000*m/q['n'],3),errors=m,share=pct(m,q['wrong']),ev=n,mean=round(n/max(1,q['runs']),1),in_line=pct(q['inside'],m),after4=pct(q['after4'],m),after16=pct(q['after16'],m),run64=pct(q['run64err'],m),delay=pct(q['missdep'],q['miss']),unmapped=pct(q['rawmiss2'],q['miss']))
if __name__=='__main__':
    for file in sys.argv[1:] or ['scan.csv']:
        print(file)
        d=defaultdict(Counter);counts=Counter()
        for n,k,q in rows(file):
            d[k].update(q);counts[k]+=1
            if q['miss']+q['miss2']>=85:print(n,score(q))
        for k,q in d.items():print('aggregate',k,counts[k],score(q))
