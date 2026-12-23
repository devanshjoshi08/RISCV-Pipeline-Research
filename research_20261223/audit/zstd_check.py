"""Cross-check all base counts and containment in the parent intervals."""
import csv
from pathlib import Path
here=Path(__file__).resolve().parent
def rows(p):return list(csv.DictReader((here/p).open()))
primary=rows('zstd_gate.csv')
ref=rows('../memory/data/mdpcover.v2.csv')
seen=0
for r in primary:
    if r['sq']!='0' or r['role']=='14':continue
    for a,b in [('writer','writer'),('path','path'),('delta','p-w')]:
        match=next(q for q in ref if q['trace']=='777.zstd_r.sp1' and q['mode']==r['role'] and q['predictor']==b)
        assert all(match[k]==r[k] for k in ['aliases','outside','loads'])
        if a!='delta':
            assert r[a+'_sel']==match['selected'] and r[a+'_wrong']==match['wrong']
        for metric in ['late','after','extra','wait']:
            x,y=[int(r[a+'_'+metric+'_'+s])for s in ['lo','hi']]
            assert int(match[metric+'0'])<=x<=y<=int(match[metric+'1']),(r['role'],b,metric,x,y)
            if r['role']=='0':assert x==int(match[metric+'0'])==y==int(match[metric+'1'])
            if a=='delta' and metric=='late':assert x==int(match['late0']) and y==int(match['late1'])
            seen+=1
endpoint=rows('zstd_endpoint.csv')
for r in endpoint:
    if r['early']=='1':continue
    baseline=next(x for x in primary if all(x[k]==r[k]for k in ['sq','drain','role']))
    for k in ('late','after','extra','wait'):
        x=int(r['delta_'+k+'_lo']);assert int(baseline['delta_'+k+'_lo'])<=x<=int(baseline['delta_'+k+'_hi'])
        if k in ('late','after'):assert x==int(baseline['delta_'+k+'_hi'])
    if r['sq']!='0':assert r['outside']=='0'
print('checked',seen,'parent metric intervals and',len(endpoint)//2,'static assignments')
