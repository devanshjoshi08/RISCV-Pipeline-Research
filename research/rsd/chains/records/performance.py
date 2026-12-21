"""Check every live capacity run against its counts and timing. Default to archived summaries."""
import csv,lzma,json,hashlib,sys,subprocess,tempfile
from collections import Counter,defaultdict
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import groups,report,read
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
file=d/'simulations.json.xz'
names='cap issued denied callbacks failed peak requests dropped errors lost_errors wp'.split()
caps=[0,53,107]
data={} if write else read(file)
runs=[];agg=defaultdict(Counter)
with tempfile.TemporaryDirectory() as tmp:
    if write:
        exe=Path(tmp)/'identity'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',d/'observe.cc','-o',exe],check=True)
    for p,letter in [('pilot2','A'),('reserved2','B')]:
        for r in csv.DictReader((d.parent/p/'runs.csv').open()):
            w=r['window']
            for cap in caps:
                key=w+'_'+str(cap)
                if write:
                    loc=Path(sys.argv[-1])/('live'+str(cap)+letter)/w
                    f=loc/'timing.bin'
                    with f.open('rb') as stream:check=subprocess.check_output([exe,str(cap)],stdin=stream,text=True)
                    data[key]=dict(log=(loc/'sim.log').read_text(),sha=hashlib.sha256(f.read_bytes()).hexdigest(),
                        reported=(loc/'counts.txt').read_text(),checked=check)
                a=data[key]
                assert a['checked'].split()[:6]==a['reported'].split()
                t=dict(zip(names,map(int,a['checked'].split()),strict=True))
                log=a['log']
                assert 'Read 2400000 instrs' in log and 'IDIOT size:' not in log
                epochs=log.split('EPOCH       Instr')[1].splitlines()[1:8]
                assert len(epochs)==7
                for j,e in enumerate(epochs):assert int(e.split()[1])==400000*(j<6)
                cycles,cond,bad,wp=[sum(int(row.split()[i]) for row in epochs[1:]) for i in [2,4,5,10]]
                assert (cond,bad,wp)==(t['requests'],t['errors'],t['wp'])
                assert cond==int(r['conditional']) and t['issued']==int(r['all_cond'])
                assert cap==t['cap'] and 0<=t['failed']<=t['denied']<=t['issued']
                assert 0<=t['lost_errors']<=t['dropped']<=t['denied']
                assert t['issued']-t['callbacks']>=t['denied']-t['failed']
                if cap:assert t['peak']<=cap
                else:
                    assert t['denied']==0
                    if w=='a_int':assert [cycles,bad,wp]==[994448,10626,715201]
                runs.append(dict(profile=p,window=w,cycles=cycles,**t,sha256=a['sha']))
                for g in ['total',w[2:]]:
                    s=agg[p,g,cap]
                    s.update({k:v for k,v in t.items() if k not in ('cap','peak')})
                    s.update(cycles=cycles);s['peak']=max(s['peak'],t['peak'])
assert len(data)==len(runs)==54
if write:file.write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode()))
report(d/'live.csv',runs,write)
report(d/'live_summary.csv',[dict(profile=p,group=g,cap=k,**s) for (p,g,k),s in agg.items()],write)
out=[]
for p in ['pilot2','reserved2']:
    for cap in [53,107]:
        def wins(g):return agg[p,g,cap]['cycles']-agg[p,g,0]['cycles']
        saved=wins('total');n=sum(wins(g)>0 for g in groups);base=agg[p,'total',cap]['cycles']
        out.append(dict(profile=p,cap=cap,capped_cycles=base,saved=saved,groups=n,passes=int(n>=4 and 400*saved>=base)))
report(d/'live_decisions.csv',out,write)
print('Unlimited vs 53 records passes?',all(r['passes'] for r in out if r['cap']==53))
