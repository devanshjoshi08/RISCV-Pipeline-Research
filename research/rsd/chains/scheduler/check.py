"""Count recorded demand issues. Prefetch reservations are deliberately omitted."""
import csv,sys,subprocess,tempfile,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import report
def read(file):return list(csv.DictReader(file.open()))
names=[p+'_'+k for p in ['mem','alu'] for k in ['total','peak','bad','excess']]
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
saved=[] if write else read(d/'lanes.csv')
out=[];deltas=[]
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'lanes'
    if write:subprocess.run(['c++','-std=c++17','-O3',d/'lanes.cc','-o',exe],check=True)
    for group in ['pilot','reserved']:
        def rows(num,what='runs'):return read(d.parent/(group+num)/(what+'.csv'))
        for a,b in zip(rows(''),rows('2'),strict=True):
            for field in 'window instructions pieces conditional warm_cond all_cond'.split():assert a[field]==b[field]
            for num,r in zip(['','2'],[a,b]):
                key=r['window']
                if write:
                    path=Path(sys.argv[-1])/(group+num)/key/'timing.bin'
                    assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
                    with path.open('rb') as f:
                        vals=list(map(int,subprocess.check_output([exe],stdin=f).split()))
                else: vals=[int(saved[len(out)][k]) for k in names]
                data=dict(zip(names,vals,strict=True))
                assert data['mem_total']+data['alu_total']==int(r['pieces'])
                for kind,width in [('mem',8),('alu',16)]:
                    peak,bad,extra=[data[kind+'_'+k] for k in ('peak','bad','excess')]
                    assert (peak>width)==(bad>0)==(extra>0) and bad<=extra<=bad*max(0,peak-width)
                    if num:assert not bad
                out.append(dict(profile=group+num,window=key,**data))
            for k in ['mem_total','alu_total']:assert out[-2][k]==out[-1][k]
            deltas.append(dict(window=key,**{k:int(b[k])-int(a[k]) for k in ['cycles','errors','wrong_path']}))
        for a,b in zip(rows('','decisions'),rows('2','decisions'),strict=True):
            assert (a['metric'],a['test'],a['passes'])==(b['metric'],b['test'],b['passes'])
report(d/'lanes.csv',out,write)
report(d/'deltas.csv',deltas,write)
for p in ['pilot','reserved']:
    subset=[a for a in out if a['profile']==p]
    for k in ['mem','alu']:
        print(p,k,max(a[k+'_peak'] for a in subset),sum(a[k+'_bad'] for a in subset),sum(a[k+'_excess'] for a in subset))
    print('Changes',p,[sum(r[k] for r in deltas if (r['window'][0]=='c')==(p=='reserved')) for k in ('cycles','errors','wrong_path')])
