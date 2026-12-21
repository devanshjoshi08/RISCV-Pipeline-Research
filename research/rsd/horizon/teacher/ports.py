from pathlib import Path
from collections import Counter,defaultdict
import csv,io,subprocess,tempfile,hashlib,sys
d=Path(__file__).resolve().parent
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
def read(name):return list(csv.DictReader((d/(name+'.csv')).open()))
def check(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    p=d/(name+'.csv')
    if write:p.write_text(s.getvalue())
    else:assert p.read_text()==s.getvalue()
initial={(r['window'],r['category'],int(r['index']),int(r['policy'])):r for r in read('runs') if r['lag']=='2'}
cols='index single mask disagreements errors repair lost_slow lost_fix skipped'.split()
if not paths:old=iter(read('policies'))
rows=[]
total=defaultdict(Counter)
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'ports'
    if paths:subprocess.run(['c++','-std=c++17','-O3','-Wall','-Werror',d/'ports.cc','-o',exe],check=True)
    for meta in read('inputs'):
        k,g=meta['window'],meta['category']
        if paths:
            path=Path(paths[0])/(k+'_'+g)/'labels.bin'
            assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
            with path.open('rb') as f:
                raw=iter(subprocess.check_output([exe,meta['warm']],stdin=f,text=True).splitlines())
        for h in [0,1]:
            for port in range(7):
                for mask in range(8):
                    if paths:v=list(map(int,next(raw).split(',')))
                    else:
                        r=next(old)
                        v=[int(r[c]) for c in cols]
                    assert v[:3]==[h,port,mask] and len(v)==9
                    if port==0 and mask in [0,1,2,7]:
                        base=initial[k,g,h,{0:0,1:4,2:5,7:2}[mask]]
                        assert v[3:5]==[int(base[c]) for c in cols[3:5]]
                    assert all(n>=0 for n in v)
                    if not mask:loss=v[-3:]
                    assert v[-3:]==loss and (port or loss==[0,0,0])
                    rows.append(dict(window=k,category=g,**dict(zip(cols,v))))
                    for group in (g,'all'):total[group,h,port,mask].update(dict(zip(cols[3:],v[3:])))
        if paths:assert next(raw,None) is None
orig=read('ports')
assert all(r['skipped']==0 and all(str(r[k])==v for k,v in a.items()) for r,a in zip([r for r in rows if r['single']<2],orig,strict=True))
check('policies',rows)
summary=[]
for (g,h,p,m),r in total.items():
    base=total[g,h,p,0]['disagreements']
    delta=r['disagreements']-base
    summary.append(dict(category=g,index=h,single=p,mask=m,**r,extra=delta))
    if m==5 and g=='all':
        allfix=total[g,h,p,7]['disagreements']
        print(h,p,'slow',base,'both weak',r['disagreements'],'once',allfix,'pass',delta*100<=-base and base+delta<allfix)
check('limits',summary)
