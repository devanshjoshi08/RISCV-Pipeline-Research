"""Offline accounting or full service replay using original paired timing files."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,sys,tempfile,subprocess,json,hashlib
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import groups,report
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
p=d/'evidence.json'
data={} if write else json.loads(p.read_text())
raw=list(csv.DictReader((d.parent/'modern/training.csv').open()))
if write:
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'queue'
        subprocess.run(['c++','-O3','-std=c++17','-Wall','-Wextra','-Werror',d/'queue.cc','-o',exe],check=True)
        for r in raw:
            w=r['window'];mode=r['mode']
            name=mode+('B' if w[0]=='c' else 'A')
            f=Path(sys.argv[2])/'modern'/name/w/'timing.bin'
            assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
            with f.open('rb') as stream:data[w+'_'+mode]=subprocess.check_output([exe,mode],stdin=stream,text=True)
assert len(data)==36
agg=defaultdict(Counter);rows=[]
for r in raw:
    pfx=r['profile'];w=r['window'];mode=r['mode']
    control,*lines=data[w+'_'+mode].splitlines()
    assert control.split()==[r[k] for k in ('issued','pending','peak')],(w,mode,control,r)
    seen=set()
    for line in lines:
        kib,width,bits,cap,n,errors,denied,bad,later=map(int,line.split())
        key=kib,width,bits
        assert key not in seen;seen.add(key)
        assert bits!=91 or mode=='retire'
        assert cap==(kib*8192-45*(bits==91))//(bits+24)
        assert n>=denied>=bad>=0 and bad<=errors==int(r['errors'])
        assert 0<=later<=n-denied and (width or later==0)
        if not width and int(r['peak'])<=cap:assert not denied
        c=Counter(requests=n,errors=errors,denied=denied,denied_errors=bad,delayed=later)
        rows.append(dict(profile=pfx,window=w,mode=mode,kib=kib,width=width,bits=bits,capacity=cap,**c))
        for g in [w[2:],'total']:agg[pfx,g,mode,kib,width,bits].update(c)
    assert len(seen)==(12 if mode=='retire' else 8)
if write:p.write_text(json.dumps(data,sort_keys=True,indent=1)+'\n')
report(d/'results.csv',rows,write)
report(d/'summary.csv',[dict(profile=p,group=g,mode=m,kib=k,width=width,bits=b,**t) for (p,g,m,k,width,b),t in agg.items()],write)
out=[]
for p in ['pilot2','reserved2']:
    for kib in [1,2]:
        for mode in ['retire','execute']:
            def paired(g):
                x=agg[p,g,mode,kib,2,128];y=agg[p,g,'retire',kib,2,91]
                assert x['requests']==y['requests']>0
                return x['denied']-y['denied'],x['requests']
            gain,n=paired('total')
            wins=sum(100*paired(g)[0]>=paired(g)[1] for g in groups)
            out.append(dict(profile=p,kib=kib,control=mode,admissions=gain,requests=n,groups=wins,passes=int(wins>=4 and 100*gain>=n)))
report(d/'decisions.csv',out,write)
print('Sizes passing both', [k for k in [1,2] if all(r['passes'] for r in out if r['kib']==k)])
