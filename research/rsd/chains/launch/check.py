"""Replay causal address requests or check the archived counters and frozen gates offline."""
from pathlib import Path
import csv,tempfile,subprocess,sys,hashlib,itertools
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import report,groups
def read(f):return list(csv.DictReader(f.open()))
rules='all terminal longest merge quant best'.split()
methods='last stride stable union oracle'.split()
fields='requests matches events ticks helped gain'.split()
profiles=['pilot2','reserved2','pilot','reserved']
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
def generate(pair):
    p,r=pair
    f=Path(sys.argv[2])/p/r['window']/'timing.bin'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    with f.open('rb') as data:
        rows=subprocess.check_output([exe],stdin=data,text=True).splitlines()
    return [dict(profile=p,window=r['window'],policy=k,method=m,
            **dict(zip(fields,map(int,row.split()),strict=True)))
            for (k,m),row in zip(itertools.product(rules,methods),rows,strict=True)]
path=d/'results.csv'
jobs=[(p,r) for p in profiles for r in read(d.parent/p/'runs.csv')]
if write:
    with tempfile.TemporaryDirectory() as tmp,ThreadPoolExecutor(2) as pool:
        exe=Path(tmp)/'forecast'
        subprocess.run(['c++','-O3','-Wall','-Wextra','-Werror','-std=c++17',d/'model.cc','-o',exe],check=True)
        rows=[r for batch in pool.map(generate,jobs) for r in batch]
else:rows=read(path)
meta={(p,r['window']):r for p in profiles for r in read(d.parent/p/'frontier.csv')}
agg=defaultdict(Counter);seen={}
for r in rows:
    p,w,k,m=[r[t] for t in ('profile','window','policy','method')]
    c=Counter({t:int(r[t]) for t in fields})
    assert min(c.values())>=0 and c['matches']<=c['requests'] and c['helped']<=c['events']
    assert c['gain']<=c['ticks'] and c['helped']<=c['gain']
    assert c['events']==int(meta[p,w]['late']) and c['ticks']==int(meta[p,w]['ticks'])
    assert (p,w,k,m) not in seen
    seen[p,w,k,m]=c
    for g in ['total',w[2:]]:agg[p,g,k,m].update(c)
assert len(seen)==len(jobs)*len(rules)*len(methods)
for p,r in jobs:
    w=r['window']
    for k in rules:
        a,b,c,u,o=[seen[p,w,k,m] for m in methods]
        assert o['matches']==o['requests']
        assert a['requests']<=u['requests']<=a['requests']+b['requests']
        for j in fields:
            assert a[j]<=u[j] and c[j]<=b[j]<=u[j]
            if j!='requests':assert u[j]<=o[j]
        for m in methods:assert seen[p,w,k,m]<=seen[p,w,'all',m]
if write:report(path,rows,True)
summary=[dict(profile=p,group=g,policy=k,method=m,**a) for (p,g,k,m),a in agg.items()]
report(d/'summary.csv',summary,write)
decisions=[]
for p in profiles:
    def get(k,g='total'):return agg[p,g,k,'union']
    allreq=get('all')
    wins=sum(get('all',g)['gain']*100>=get('all',g)['ticks']*2 for g in groups)
    ok=allreq['gain']*100>=allreq['ticks']*5 and wins>=4
    print(p,allreq['gain'],'/',allreq['ticks'],wins,'of six categories, address screen passes?',ok)
    for k in rules:
        h=get(k)
        retains=h['gain']*4>=allreq['gain']*3
        sparse=h['requests']*4<=allreq['requests']
        better=all(h['gain']>get(j)['gain'] and h['gain']*get(j)['requests']>get(j)['gain']*h['requests'] for j in ['terminal','longest'])
        decisions.append(dict(profile=p,policy=k,groups=wins,address=int(ok),coverage=int(retains),sparse=int(sparse),beats_both=int(better),advance=int(ok and retains and sparse and better and k in ('merge','quant'))))
report(d/'decisions.csv',decisions,write)
