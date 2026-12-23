from run import rows,D
from collections import defaultdict
for f in ['quick','latest','latest_weak']:
    d=defaultdict(dict)
    for r in rows(D/(f+'.csv')):d[r['suite']+'/'+r['case']][r['mode']]=r
    if f=='latest':
        for x in rows(D/'last.csv'):
            r=d[x['suite']+'/'+x['case']].get(x['mode'])
            if r:assert all(r[k]==v for k,v in x.items()if k!='exe_sha')
    print(f,len(d),'cases, target misses',sum(int(z['hits']['target'])for z in d.values()))
    print('arm miss delta_vs_hit wins delta_vs_short short_wins drop1_min max alloc_req_or_short_installed')
    for m in next(iter(d.values())):
        get=lambda name,k='miss':[int(c[name][k])for c in d.values()]
        diff=[x-y for x,y in zip(get('hits'),get(m))]
        delta=[x-y for x,y in zip(get(m),get('short'))]
        print(m,sum(get(m)),sum(diff),sum(x>0 for x in diff),sum(delta),sum(x>0 for x in delta),sum(diff)-max(diff),sum(diff)-min(diff),sum(get(m,'alloc_req')))
