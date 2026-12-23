"""Audit archived predictor and recovery trajectories against ordered branch streams."""
from pathlib import Path
from collections import Counter
import struct,csv,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'timed';S=ROOT/'scratch/timed'
def read(path,sha):
    data=path.read_bytes();assert hashlib.sha256(data).hexdigest()==sha;return data
def panel(tag):
    return {(x['case'],int(x['banks']),int(x['id'])):dict(x,tag=tag) for x in csv.DictReader((T/(tag+'.csv')).open())}
def events(r):
    n=r['case']
    path=S/r['tag']/(n+'_'+r['banks']+'_'+r['id']+'.bp')
    misses={i:(pc,f,t) for i,pc,f,d,t,b in struct.iter_unpack('<QQ4I',read(path.with_suffix('.hit'),r['miss_sha']))if b&1}
    prev=0;end=False;offset=None
    for pc,i,f,d,u,y,p,z,b,w,a,l,v in struct.iter_unpack('<Q4I8B',read(path,r['predict_sha'])):
        if i<500000:
            assert f==u;continue
        if i>=1500000:break
        if u:
            assert not end and d and d>=f and u==max(d+2,prev+1),(n,i,f,d,u,prev)
            prev=u
        else:end=True
        assert w==(i<int(r['warm'])) and (p or z)==a
        if i in misses:
            x,fetch,finish=misses[i]
            if offset is None:offset=f-fetch
            assert x==pc and fetch+offset==f and (finish+offset==d or finish+offset<=d)
        elif not w and d:assert y==a
        yield (pc,i,y),(p,z,a,w,d,u,misses.get(i))
def targets(n):
    path=ROOT/'scratch/edges/gtrace_v2'/(n+'.edge')
    prior={}
    for pc,dst,start,i,k,y,_,__ in struct.iter_unpack('<QQQI4B',path.read_bytes()):
        if i>=1500000:break
        if k==2 and i>=500000:
            other=prior.get(pc>>2)
            yield (pc,i,y),int(other is not None and other[0]!=pc and other[1]!=2)
        if y:prior[pc>>2]=(pc,k)
def pair(a,b):
    n=a['case'];z=Counter()
    for ((pc,i,y),collide),(k,r),(l,v) in zip(targets(n),events(a),events(b),strict=True):
        assert (pc,i,y)==k==l
        p,forced,issued,warm,done,trained,miss=r
        p2,f2,i2,w2,d2,u2,m2=v
        z['forced']+=forced;z['applied']+=issued!=p;z['prior_alias']+=forced and collide
        z['different_btb']+=forced!=f2
        z['prefix']+=(issued!=y)-(i2!=y)
        z['unt']+=not trained or not u2
        if warm or w2 or not done or not d2:
            z['excluded']+=1;continue
        z['raw']+=(p!=y)-(p2!=y)
        z['clean']+=(issued!=y)-(i2!=y)
        z['recovery']+=bool(miss)-bool(m2)
        z['direction_wins']+=issued!=y and i2==y
        z['target_too']+=issued!=y and i2==y and m2!=None
        z['direction_losses']+=issued==y and i2!=y
        z['target_before']+=issued==y and i2!=y and miss!=None
        z['other']+=issued==i2 and bool(miss)!=bool(m2)
        if (issued!=y) and not miss:z['not_logged']+=1
        if (i2!=y) and not m2:z['not_logged']+=1
    assert z['prefix']==int(a['issued'])-int(b['issued']) and z['applied']==int(a['forced'])
    return z
def main():
    panels={k:panel(k)for k in ('feedback','bank','native','control')}
    keys='prefix raw clean recovery excluded unt forced applied prior_alias different_btb direction_wins target_too direction_losses target_before other not_logged'.split()
    print('panel,case,'+','.join(keys),flush=True)
    for tag,src,a,p,dst,b,q in [('key3','feedback',20,0,'feedback',20,9),('paid','feedback',20,0,'bank',19,9),('native','native',20,0,'native',20,9),('vs_pc','control',20,19,'feedback',20,9)]:
        for name,j,m in panels[src]:
            if j!=a or m!=p:continue
            z=pair(panels[src][name,a,p],panels[dst][name,b,q])
            print(tag,name,*(z[k]for k in keys),sep=',',flush=True)
if __name__=='__main__':main()
