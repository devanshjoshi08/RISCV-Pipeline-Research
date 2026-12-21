"""Retrospective conditional overlap controls. All probabilities are descriptive."""
import csv,lzma,sys,tempfile,json,hashlib,subprocess
from collections import Counter,defaultdict
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import read,report
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
cells=['pip','key','base','both','mpp']
source=d/'blocks.json.xz'
def table(n):return list(csv.DictReader((d/n).open()))
runs={(r['window'],r['policy']):r for r in table('runs.csv')}
ref={(r['window'],r['variant']):r for r in table('overlap.csv') if r['reference']=='small'}
if write:
    result={}
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'strata'
        subprocess.run(['c++','-O3','-std=c++17','-Wall','-Wextra','-Werror',d/'strata.cc','-o',exe],check=True)
        events={n:read(d/(n+'.json.xz')) for n in ['large']+cells}
        for (w,k),r in runs.items():
            if k!='small':continue
            f=Path(sys.argv[-1])/r['profile']/w/'timing.bin'
            assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
            for n,h in events.items():(Path(tmp)/n).write_text(h[w]['misses'])
            with f.open('rb') as stream:
                result[w]=subprocess.check_output([exe,*events.keys()],stdin=stream,cwd=tmp,text=True)
    source.write_bytes(lzma.compress(json.dumps(result,sort_keys=True).encode(),preset=2))
totals=defaultdict(Counter)
data=read(source)
def scaled(c):return {k:round(v,4) for k,v in c.items()}
rows=[]
for (w,n),r in runs.items():
    if n!='small':continue
    p=r['profile']
    agg=defaultdict(Counter)
    for line in data.pop(w).splitlines():
        phase,t,amount,sm,lg,*others=map(int,line.split())
        assert len(others)==15 and 0<=sm<=t and 0<=lg<=t and t
        for j,k in enumerate(cells):
            a,pair,actual=others[j*3:j*3+3]
            assert 0<=pair<=min(lg,a)<=max(lg,a)<=t and 0<=actual<=amount
            if pair==t:assert actual==amount
            if not pair:assert not actual
            c=agg[phase,k]
            c.update(n=t,small=sm,large=lg,third=a,charge=amount,observed=actual,
                independent=amount*lg*a/(t*t),joint=amount*pair/t,singleton=amount*(t==1),
                constant=amount*(pair in [0,t]),fixed=amount*(pair==t),repeated_actual=actual*(t>1))
    for phase in range(2):
        for k in cells:
            c=agg[phase,k]
            assert c['n']==int(r['conditional']) and c['small']==int(r['errors'])
            assert c['large']==int(runs[w,'large']['errors']) and c['third']==int(runs[w,k]['errors'])
            assert c['observed']==int(ref[w,k]['shared_late_charge']) and c['charge']==int(r['late_charge'])
            rows.append(dict(profile=p,window=w,variant=k,phase=phase,**scaled(c)))
            totals[p,k,phase].update(c)
assert not data
report(d/'strata.csv',rows,write)
report(d/'conditional.csv',[dict(profile=p,variant=k,phase=phase,**scaled(c)) for (p,k,phase),c in totals.items()],write)
print('Conditioned overlap verified for',len(rows),'rows')
