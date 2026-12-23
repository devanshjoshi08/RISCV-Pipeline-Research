#!/usr/bin/env python3
import pathlib,csv,collections
base=pathlib.Path(__file__).resolve().parent
ids={int(r['id']):r['name'] for r in csv.DictReader(open(base/'gpr.csv'))}
if __name__=='__main__':
    p=base/'ablate.csv'
    by=collections.defaultdict(dict)
    for row in csv.DictReader(open(p if p.exists() else p.with_suffix('.csv.tmp'))):
        k=row.pop('name');e=row.pop('experiment');m=row.pop('map')
        by[k,e][m]={a:int(b) for a,b in row.items()}
    for (k,e),y in by.items():
        if 'byte' not in y:continue
        r,b=y['raw'],y['byte']
        def effect(x):return round(100*(x-1),3)
        delta=effect(b['tage']/r['tage'])
        a,c=('tage','next') if k.startswith('GMS') else ('tage','stride') if k.startswith('Ligra') else ('bimodal','gshare') if k.startswith('657') else ('bimodal','tage')
        left,right=effect(r[a]/r[c]),effect(b[a]/b[c])
        if e.startswith('only') and len(e)>4 and abs(delta)<0.05 and abs(left-right)<.05:continue
        if e.startswith('only') and len(e)>4:e=ids[int(e[4:])]
        print(k,e,delta,a,c,left,right)
