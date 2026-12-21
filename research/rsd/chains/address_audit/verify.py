"""Reduce the independent per-window bitmasks and check all-load traffic."""
import collections, csv, io, pathlib, sys
d=pathlib.Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Assertions required')
def rows(path):return list(csv.DictReader(path.read_text().splitlines()))
def save(name,table):
    f=io.StringIO()
    w=csv.DictWriter(f,table[0],lineterminator='\n')
    w.writeheader()
    w.writerows(table)
    p=d/name
    if '--emit' in sys.argv:p.write_text(f.getvalue())
    else:assert p.read_text()==f.getvalue(),p
stats=collections.defaultdict(collections.Counter)
seen=set()
for r in rows(d/'states.csv'):
    name=r['window']
    m,n=int(r['flags']),int(r['count'])
    assert 0<=m<2048 and n>0 and (name,m) not in seen
    seen.add((name,m))
    multi,warm,eq,last,h_last,gap,stride,h_stride,dup,stable,blocked=[m>>i&1 for i in range(11)]
    assert stable<=stride<=last and dup<=stride and h_stride<=stride and h_last<=last
    assert gap<=last and blocked+stride<=last and warm<=multi
    assert not dup or h_last==h_stride
    assert not (h_stride and h_last) or dup
    stats[name].update(loads=n,multi=n*multi,warm=n*warm,tie=n*eq,gap=n*gap,blocked=n*blocked,
             last=n*last,h_last=n*h_last,stride=n*stride,h_stride=n*h_stride,
             stable=n*stable,h_stable=n*stable*h_stride,dup=n*dup,h_dup=n*dup*h_last,
             union=n*(last+stride-dup),h_union=n*(h_last|h_stride),oracle=n,h_oracle=n)
cohorts={cohort:[r['window'] for r in rows(d.parent/cohort/'runs.csv')] for cohort in ('pilot2','reserved2')}
assert set(stats)==set(sum(cohorts.values(),[]))
out=[]
expected={}
for cohort,names in cohorts.items():
    total=collections.Counter()
    for name in names:
        c=stats[name]
        assert c['last']+c['stride']-c['dup']==c['union']
        assert c['h_last']+c['h_stride']-c['h_dup']==c['h_union']<=c['loads']
        out.append(dict(cohort=cohort,window=name,**c))
        total.update(c)
        for p in ['last','stride','stable','union','oracle']:
            expected[name,p]=c[p],c['h_'+p]
    out.append(dict(cohort=cohort,window='total',**total))
    print(cohort,dict(total))
save('census.csv',out)
# Compare only the all-load request and match columns.
summary=collections.defaultdict(collections.Counter)
for r in rows(d.parent/'launch'/'results.csv'):
    if r['policy']!='all' or r['profile'] not in cohorts:continue
    cohort,name,p=r['profile'],r['window'],r['method']
    assert name in cohorts[cohort]
    actual=int(r['requests']),int(r['matches'])
    want=expected.pop((name,p))
    assert actual==want,(cohort,name,p,actual,want)
    for g in ('total',name.split('_',1)[1]):
        summary[cohort,g,p].update(requests=want[0],matches=want[1])
assert not expected
n=len(summary)
for r in rows(d.parent/'launch'/'summary.csv'):
    if r['policy']!='all' or r['profile'] not in cohorts:continue
    key=r['profile'],r['group'],r['method']
    want=summary.pop(key)
    assert all(int(r[k])==v for k,v in want.items()),key
assert not summary
print('Verified',len(stats)*5,'window rows and',n,'summary rows for all loads')
