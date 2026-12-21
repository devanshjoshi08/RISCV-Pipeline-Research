"""Check paired scores against the independent high-precision calculation."""
from score import read
assert __debug__
d={(r['model'],r['candidate'],r['control']):r for r in read('results') if r['cohort']=='transfer'}
count=0
for q in read('independent'):
    if q['group']!='all':continue
    r=d[q['model'],q['candidate'],q['control']]
    for a,b in [('n','programs'),('wins','wins'),('ties','ties'),('losses','losses'),
                ('cycles','delta_cycles'),('errors','delta_direction_misses')]:
        assert r[a]==q[b],(r,q)
    for a,b in [('cycle_pct','geo_cycles_pct'),('mpki','mean_delta_mpki'),
                ('omit_min_pct','omit_min_geo_cycles_pct'),('omit_max_pct','omit_max_geo_cycles_pct')]:
        assert abs(float(r[a])-float(q[b]))<=0.00000051,(r,q)
    count+=1
assert count==21
print('All 21 independent contrasts agree with paired score, direction counts and omission bounds')
