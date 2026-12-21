"""Archive changed shadow decisions with raw counters. Default to offline validation."""
import csv,sys,hashlib,lzma,tempfile,json,subprocess
from pathlib import Path
from collections import defaultdict,Counter
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import report,groups,read
profiles=['pilot2','reserved2']
rules='blocked strong weak medium ideal'.split()
fields='conditional errors all_cond updates tag sign strength weak_cross extra1 extra4'.split()
counters='blocked_rows bypass matched strength_match affected strength_affected'.split()
def source(tmp,folder):
    exe=tmp/'inspect'
    subprocess.run(['c++','-O3','-std=c++17','-Wall','-Wextra','-Werror',d/'read.cc','-o',exe],check=True)
    data={}
    for p,name in zip(profiles,['portsA','portsB']):
        checks=read(d.parent/p/'observations.json.xz')
        for w,record in checks.items():
            path=(folder/name/w).resolve()
            assert hashlib.sha256((path/'timing.bin').read_bytes()).hexdigest()==record['sha']
            assert (path/'sim.log').read_text()==record['log']
            with (path/'timing.bin').open('rb') as stream:
                r=subprocess.run([exe],cwd=path,stdin=stream,capture_output=True,check=True,text=True)
            data[w]=[r.stderr,r.stdout]
    return data
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
path=d/'observations.json.xz'
if write:
    with tempfile.TemporaryDirectory() as tmp:data=source(Path(tmp),Path(sys.argv[-1]))
else:data=read(path)
archive=dict(data)
results=[];updates=[]
agg=defaultdict(Counter)
for p in profiles:
    for r in csv.DictReader((d.parent/p/'runs.csv').open()):
        w=r['window']
        values,changes=data.pop(w)
        arr=list(map(int,values.split()))
        assert len(arr)==22
        t=dict(zip(fields,arr[:10]))
        assert all(t[k]==int(r[k]) for k in fields[:3])
        assert t['weak_cross']<=t['strength']<=t['updates'] and t['extra4']<=t['extra1']
        assert max(t['tag'],t['sign'])<=t['updates']-t['strength']<=t['tag']+t['sign']
        updates.append(dict(window=w,**t))
        for mode in range(2):
            h=dict(zip(counters,arr[10+mode*6:16+mode*6]))
            assert h['strength_affected']<=h['affected']<=h['matched']<=h['blocked_rows']
            prev=0
            scores=[Counter(conditional=t['conditional'],errors=t['errors'],**h,lost=0,gained=0,
                            loss_ticks=0,gain_ticks=0,delta=0,delta_ticks=0) for _ in rules]
            for line in changes.splitlines():
                j,id,c,taken,life=map(int,line.split())
                if j!=mode:continue
                assert 400000<id<=2400000 and prev<id
                prev=id
                base=(c>>5)&1
                assert c&31!=31*base and (c>>6)&63
                for i,s in enumerate(scores):
                    if ((c>>i)&1)==base:continue
                    lost=base==taken
                    s.update(lost=int(lost),gained=int(not lost),loss_ticks=life*lost,gain_ticks=life*(not lost),
                             delta=1 if lost else -1,delta_ticks=life if lost else -life)
            for k,s in zip(rules,scores):
                assert s['lost']+s['gained']<=h['affected']
                assert s['lost']-s['gained']==s['delta'] and s['loss_ticks']-s['gain_ticks']==s['delta_ticks']
                results.append(dict(profile=p,window=w,parts=4**mode,policy=k,**s))
                for g in ['total',w[2:]]:agg[p,g,4**mode,k].update(s)
assert not data
report(d/'updates.csv',updates,write)
report(d/'results.csv',results,write)
report(d/'summary.csv',[dict(profile=p,group=g,parts=m,policy=k,**s) for (p,g,m,k),s in agg.items()],write)
decisions=[]
for p in profiles:
    for m in [1,4]:
        def get(k,g='total'):return agg[p,g,m,k]
        a=get('blocked');b=get('strong')
        wins=sum(get('blocked',g)['delta']>get('strong',g)['delta'] for g in groups)
        extra=a['delta'];saved=extra-b['delta']
        decisions.append(dict(profile=p,parts=m,errors=a['errors'],extra=extra,recovered=saved,groups=wins,
                              passes=int(200*extra>=a['errors'] and 2*saved>=extra and wins>=4)))
report(d/'decisions.csv',decisions,write)
if write:
    path.write_bytes(lzma.compress(json.dumps(archive,sort_keys=True).encode()))
print('Four-subbank design passes?',all(r['passes'] for r in decisions if r['parts']==4))
