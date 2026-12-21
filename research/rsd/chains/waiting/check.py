"""Check late redirects offline. Use --write with fresh timing data for a full regeneration."""
import sys,csv,tempfile,hashlib,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import groups,report
def read(p):return list(csv.DictReader(p.open()))
rules='every late all last best generous'.split()
fields='flips wrong timely saved harm reduced'.split()
ages=[16,32,64]
profiles=['pilot2','reserved2']
path=d/'results.csv'
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
meta={(p,r['window']):r for p in profiles for r in read(d.parent/p/'runs.csv')}
rows=[]
if write:
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'age'
        subprocess.run(['c++','-O3','-Wall','-Wextra','-Werror','-std=c++17',d/'model.cc','-o',exe],check=True)
        for (p,w),r in meta.items():
            path_in=Path(sys.argv[2])/p/w/'timing.bin'
            assert hashlib.sha256(path_in.read_bytes()).hexdigest()==r['sha256']
            with path_in.open('rb') as f:
                counts,*lines=subprocess.check_output([exe],stdin=f,text=True).splitlines()
            assert counts.split()==[r[k] for k in ('conditional','errors','wrong_path')]
            for (age,k),line in zip(product(ages,rules),lines,strict=True):
                a,*data=map(int,line.split())
                assert age==a
                rows.append(dict(profile=p,window=w,age=age,policy=k,**dict(zip(fields,data,strict=True))))
else:rows=read(path)
agg=defaultdict(Counter)
seen={}
for r in rows:
    p,w,a,k=r['profile'],r['window'],int(r['age']),r['policy']
    t=Counter({j:int(r[j]) for j in fields})
    assert 0<=t['timely']<=t['wrong']<=t['flips']<=int(meta[p,w]['conditional'])
    assert t['wrong']<=int(meta[p,w]['errors']) and t['saved']<=int(meta[p,w]['wrong_path'])
    assert t['harm']-t['reduced']==a*(t['flips']-t['wrong'])
    assert (p,w,a,k) not in seen
    seen[p,w,a,k]=t
    for g in ['total',w[2:]]:
        agg[p,g,a,k].update(t)
        agg[p,g,a,k].update(net=t['saved']-t['harm'],favorable=t['saved']-t['reduced'],charge=int(meta[p,w]['wrong_path']))
assert len(seen)==len(meta)*len(ages)*len(rules)
for p,w in meta:
    for a in ages:
        every,late,alltrain,last,best,generous=[seen[p,w,a,k] for k in rules]
        for r in [late,alltrain,last,best,generous]:assert r<=every
        assert best<=generous and best['saved']>=best['harm']
        assert generous['saved']-generous['reduced']>=best['saved']-best['reduced']
        if a!=16:assert every['flips']<=seen[p,w,a//2,'every']['flips']
if write:report(path,rows,True)
report(d/'summary.csv',[dict(profile=p,group=g,age=a,policy=k,**t) for (p,g,a,k),t in agg.items()],write)
decisions=[]
for p,a in product(profiles,ages):
    def get(k,g='total'):return agg[p,g,a,k]
    late=get('late');adv=late['net']-get('all')['net']
    wins=sum(get('late',g)['net']>0 for g in groups)
    passes=int(wins>=4 and late['net']*100>=late['charge'] and adv*200>=late['charge'])
    decisions.append(dict(profile=p,age=a,net=late['net'],favorable=late['favorable'],advantage=adv,charge=late['charge'],positive=wins,passes=passes))
report(d/'decisions.csv',decisions,write)
print('Common ages advancing', [a for a in ages if all(r['passes'] for r in decisions if r['age']==a)])
