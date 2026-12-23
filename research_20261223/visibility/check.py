from run import R,D,rows,sha
init={r['name']:r for r in rows(R/'inputs/gtrace_v2_prefix.csv')}
later={r['name']:r for r in rows(R/'inputs/gtrace_last.csv')}
assert init.keys()==later.keys() and len(init)==12
assert all(init[n]['url']!=t['url'] and init[n]['sha256']!=t['sha256'] for n,t in later.items())
for r in rows(R/'branches/hidden_late.csv'):
    z=next(v for v in rows(R/'frontend/gtrace_last_census.csv')if v['name']==r['name'])
    assert r['sha256']==later[r['name']]['sha256'] and int(z['instructions'])==int(r['macros'])
for fi in ['last','last_native','last_strong','last16']:
    x=rows(D/(fi+'.csv'));entries=x[0]['entries']
    ref=rows(R/'branches'/('hidden-Last'+entries+'-gtrace_last.csv'))
    for p in x:
        counts={tuple(r[k]for k in ('n','hits','hidden','target','start'))for r in ref if r['case']==p['case']}
        start=int(next(r['instructions']for r in rows(R/'frontend/gtrace_last_census.csv') if r['name']==p['case']))//3
        assert counts=={tuple(p[k]for k in ('n','hits','hidden','target'))+(str(start),)},(p,counts)
    print(fi,len(x),'arms vs independently decoded population',len(ref),'NG arms')
d={(x['suite'],x['case'],x['mode']):x for f in ['pilot','transfer']for x in rows(D/(f+'.csv'))}
for f in ('extra','server'):
    n=0
    for v in rows(D/(f+'.csv')):
        key=v['suite'],v['case'],v['mode']
        if key not in d:continue
        assert all(d[key][name]==value for name,value in v.items() if name!='exe_sha')
        n+=1
    print(f,n,'shared reference runs match across builds')
