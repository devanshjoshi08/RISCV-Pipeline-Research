from pathlib import Path
import csv
here=Path(__file__).resolve().parent
def rows(p):
    with p.open()as f:return [{k:v if k in ('name','mode')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
def score(p):
    q=rows(p)
    if p.stem.startswith('cbp'):
        ctrl={r['name']:r for r in rows(here.parent/'flags'/('fast_'+p.name))if r['mode']=='ref'}
        assert set(ctrl)==set(r['name']for r in q)
        for r in q:
            c=ctrl[r['name']]
            assert r['branches']==c['branches']and r['misses']==c['errors']
    for r in q:
        assert r['dead']<=r['pure']<=r['common']<=r['links']
        assert r['nta_dead']<=r['nta_clean']<=r['ntab']<=r['nta']
        assert r['takenA_bias']<=r['takenA_dead']<=r['takenA']
        assert r['deadunique']<=r['cleanunique']<=r['anyunique']<=r['misses']
        assert r['nta_dead']+r['takenA_dead']<=r['deadunique']
    tot=lambda k:sum(r[k]for r in q)
    cols=['misses','common','dead','anyunique','deadunique','ntab','nta_dead','takenA','takenA_dead','takenA_bias','drop2dead']
    print(p.stem,len(q),'n',tot('n'),*['%s %.4f'%(k,tot(k)*1e3/tot('n'))for k in cols])
    for r in sorted(q,key=lambda r:r['nta_dead']+r['takenA_dead'],reverse=True)[:3]:
        print(r['name'],*(r[k]for k in ['misses','common','dead','deadunique','nta_dead','takenA_dead','takenA_bias','drop2dead']))
if __name__=='__main__':
    for p in sorted(here.glob('*.csv')):score(p)
