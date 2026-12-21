"""Cross-study invariants separate from individual study checks."""
import csv,json,lzma,re
from pathlib import Path
d=Path(__file__).resolve().parent
def read(name):
    with (d/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def logs(name):return json.loads(lzma.decompress((d/name).read_bytes()))
loads={(r['program'],r['mode']):r for r in read('load/programs')}
agg={(r['group'],r['mode']):r for r in read('load/summary')}
for r in read('load/initial/summary'):
    result=agg[r['group'],r['mode']]
    assert all(result[k]==v for k,v in r.items())
for r in read('load/audit/six'):
    f=loads[r['program'],'full']
    v=loads[r['program'],'value']
    for a,b in [('retired','instructions'),('errors','errors'),('branches','conditional'),('eligible','eligible'),('eligible_misses','eligible_errors'),('valid_at_branch','hits'),('avoided_at_branch','saved'),('avoided_both_by_order','available_saved')]:
        assert r[a]==f[b],(r['program'],a,b,r[a],f[b])
    assert (v['hits'],v['saved'])==(r['value_hits'],r['avoided_value'])
for r in read('recent/images'):
    f=loads[r['program'],'full']
    assert int(r['early_errors'])==int(f['eligible_errors'])-int(f['other_later_errors'])
    assert r['direct']==f['eligible']
stock=logs('../tc/cbp/logs.json.xz')
full=logs('overrides/logs.json.xz')
runs={(r['window'],r['category']):r for r in read('overrides/runs') if r['mode']=='stock'}
assert len(runs)==12
for (w,g),r in runs.items():
    name=w+'_'+g+'_'
    assert re.sub(r'^SC [0-9 ]+\n','',full[name+'0'],flags=re.M)==stock[name+'-1']
for r in read('teacher/runs'):
    a=runs[r['window'],r['category']]
    for x,y in [('count','branches'),('wrong','misses'),('pending','pending')]:
        assert r[x]==a[y],(r['window'],r['category'],x)
limits={(r['category'],r['index'],r['single'],r['mask']):r for r in read('teacher/limits')}
for r in read('teacher/sensitivity'):
    src=limits[tuple(r[c] for c in ['category','index','single','mask'])]
    assert all(src[k]==v for k,v in r.items())
print('Cross-checked initial reuse results, six independent audits, all load eligibility counts, 12 full stock outputs, callback tails and port replays.')
