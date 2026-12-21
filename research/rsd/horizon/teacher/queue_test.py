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
ports={(r['window'],r['category'],int(r['index']),int(r['single']),int(r['mask'])):r for r in read('policies')}
cols='capacity index policy disagreements errors lost_slow omitted lost_fix updates'.split()
if not paths:old=iter(read('queue_runs'))
rows=[]
stats=defaultdict(Counter)
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'test'
    if paths:subprocess.run(['c++','-std=c++17','-Wall','-Werror','-O3',d/'queue.cc','-o',exe],check=True)
    for meta in read('inputs'):
        k,g=meta['window'],meta['category']
        if paths:
            file=Path(paths[0])/(k+'_'+g)/'labels.bin'
            assert hashlib.sha256(file.read_bytes()).hexdigest()==meta['sha256']
            with file.open('rb') as f:
                raw=iter(subprocess.check_output([exe,meta['warm']],stdin=f,text=True).splitlines())
        for cap in [1,2,4,8,16]:
            for pol in range(3):
                for idx in range(2):
                    for m in ([pol,pol+2] if pol else [0]):
                        if paths:v=list(map(int,next(raw).split(',')))
                        else:
                            r=next(old)
                            v=[int(r[c]) for c in cols]
                        assert v[:3]==[cap,idx,m] and len(v)==9 and min(v)>=0
                        a=dict(zip(cols,v))
                        if cap==1:
                            p=ports[k,g,idx,max(pol,1),0 if not m else 7 if m<3 else 5]
                            for c in ['disagreements','errors','lost_slow','lost_fix']:assert int(p[c])==a[c],(k,g,c,p,a)
                        if pol!=2:assert not a['omitted']
                        if pol==0:assert not a['updates']+a['lost_fix']
                        rows.append(dict(window=k,category=g,**a))
                        stats[cap,idx,m].update({c:a[c] for c in cols[3:]})
        if paths:assert next(raw,None) is None
check('queue_runs',rows)
summary=[]
for (cap,h,m),r in stats.items():
    a=stats[cap,h,0]['disagreements']
    b=stats[cap,h,m-1]['disagreements'] if m in [2,4] else a
    passed=int(m in [2,4] and r['disagreements']*100<=min(a,b)*99)
    summary.append(dict(capacity=cap,index=h,policy=m,**r,vs_slow=r['disagreements']-a,vs_unlinked=r['disagreements']-b if m in [2,4] else '',passes=passed))
check('queue_summary',summary)
for m in [2,4]:
    print('policy',m,'cells passed',sum(a['passes'] for a in summary if a['policy']==m and a['capacity'] in [4,8]),'of 4')
