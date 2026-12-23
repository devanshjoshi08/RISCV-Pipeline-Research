"""Independent two-register address role check, little-endian SPEC26 records."""
import argparse,csv,hashlib,itertools,math,struct,sys
from collections import defaultdict,Counter
from pathlib import Path
from compression import zstd
C=Path(__file__).resolve().parent
R=C.parent
# pc, control and register metadata, store0/1, load0, stored bytes, category, first store payload
record=struct.Struct('<Q8BQQQ76xB2xB264xQ120x')
assert record.size==512
def read_records(path,count):
    with zstd.open(path,'rb')as f:
        for start in range(0,count,8192):
            n=min(count-start,8192)
            block=f.read(n*512)
            assert len(block)==n*512
            yield from record.iter_unpack(block)
def extract(path,warm,total):
    # A name is identified by its most recent dynamic writer and raw register ID.
    version=list(range(256));descriptions={};seen={}
    samples=defaultdict(list);freq=Counter();unstable=set();mandatory=set()
    single={};banned=set();varies=set();signals=defaultdict(dict);duplicate=0
    for ix,z in enumerate(read_records(path,total)):
        pc,bran,taken,d0,d1,s0,s1,s2,s3,wr,wr2,rd,n,kind,payload=z
        if (wr or rd)and not bran:
            src=tuple(s for s in (s0,s1,s2,s3)if s)
            ok=all(3<=s<=18 for s in src)
            if len(src)==1 and ok and not (wr and rd):
                ver=version[src[0]]
                addr=rd or wr
                if pc in single:
                    form,initial=single[pc]
                    if addr!=initial:varies.add(pc)
                    if form!=z[1:9]:banned.add(pc)
                else:single[pc]=z[1:9],addr
                if signals[ver].setdefault(pc,addr)!=addr:banned.add(pc)
            else:banned.add(pc)
            if wr:
                shape=z[1:9],n,kind,bool(rd)
                if seen.setdefault(pc,shape)!=shape:unstable.add(pc)
                if n in (2,4,8) and not (d0 or d1 or rd or kind):
                    ids=[s for s in src if s!=26]
                    if len(ids)==2 and all(3<=s<=18 for s in ids):
                        if ids[0]==ids[1]:duplicate+=1
                        descriptions[pc]=(ids,26 in src,n)
                        samples[pc].append((wr,payload&((1<<(8*n))-1),version[ids[0]],version[ids[1]]))
                        if ix>=warm:freq[pc]+=1
                        if wr2:mandatory.add(pc)
        if d0:version[d0]=(ix+1)*256+d0
        if d1:version[d1]=(ix+1)*256+d1
    keep=varies-banned
    return descriptions,{p:v for p,v in samples.items()if p not in unstable},freq,keep,signals,duplicate,mandatory
MASK=65535
# Modular division uses enough address bits for all x86 power-of-two scales.
def options(delta):
    return {(delta//c)&MASK for c in (1,2,4,8)if not delta%c}|{(delta*j)&MASK for j in (43691,52429,36409)}
def differences(u,v,one,signals,enabled):
    if u==v:return {0}
    if not enabled or u not in signals or v not in signals:return None
    assert u%256==v%256
    a,b=signals[u],signals[v]
    candidates=None
    for pc in (a.keys()&b.keys()):
        if pc in one:
            r=options(a[pc]-b[pc])
            candidates=r if candidates is None else candidates&r
    return candidates
def catalog(ip):
    # Unknown data source or immediate, mod/rm and SIB sharing permitted.
    single=(1,2,3,4,5,8,9)
    step={(0,0)}
    if not ip:
        for c in single:step.update(((0,c),(c,0)))
        for c in (1,2,4,8):step.update(((1,c),(c,1)))
    return set(itertools.product((-1,0,1),sorted(step)))
def fits(e,dv,da,diff):
    src,(a,b)=e
    x,y=diff
    if src<0 and dv:return False
    if src>=0:
        if diff[src] is not None and dv&MASK not in diff[src]:return False
        if src==0:x=(dv&MASK,)
        else:y=(dv&MASK,)
    # Project a free variable away. Remaining delta must be divisible by the gcd.
    if not a:x=(0,)
    if not b:y=(0,)
    if x is None and y is None:return da%math.gcd(65536,a,b)==0
    if x is None:return any(not (da-b*z)%math.gcd(65536,a)for z in y)
    if y is None:return any(not (da-a*z)%math.gcd(65536,b)for z in x)
    return any(not ((a*p+b*q-da)&MASK)for p in x for q in y)
def solve(inp,depth):
    desc,samples,weights,one,signals,dups,multi=inp
    totals=Counter()
    rows=[]
    for pc,h in samples.items():
        ids,ip,width=desc[pc];alive=catalog(ip);noise=False
        for i in range(1,len(h)):
            a,v,r,s=h[i]
            for j in range(max(i-max(depth,1),0),i):
                q,w,t,u=h[j]
                x=differences(r,t,one,signals,depth)
                y=differences(s,u,one,signals,depth)
                if x==set() or y==set():noise=True
                if x is None and y is None and w==v and (a-q)&7==0 and a==q:continue
                alive={e for e in alive if fits(e,v-w,a-q,(x or None,y or None))}
            if not alive:break
        n=weights[pc]
        masks={int(a!=0)+2*int(b!=0)for _,(a,b)in alive}
        srcs={s for s,_ in alive}
        totals['measured']+=n
        totals['bad']+=n*(not alive)
        totals['noise']+=n*noise
        totals['unique']+=n*(len(masks)==1)
        totals['exclude_last']+=n*bool(alive and not any(m&2 for m in masks))
        totals['must_last']+=n*bool(alive and all(m&2 for m in masks))
        totals['data_last']+=n*(srcs=={1})
        totals['multi']+=n*(pc in multi)
        totals['same_name']+=n*(ids[0]==ids[1])
        totals['exclude_duplicated_slot']+=n*bool(ids[0]==ids[1]and alive and not any(m&2 for m in masks))
        rows.append([hex(pc),*ids,width,int(ip),n,len(h),len(alive),sum(1<<m for m in masks),sum(1<<(m+1)for m in srcs)])
    totals['dup_total']=dups
    return totals,rows
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--select',nargs='+',default=['706','707','708','727','777'])
    p.add_argument('--stage',default='v2',choices=['v2','phase2'])
    p.add_argument('--tag',default='roles')
    p.add_argument('--depth',nargs='+',type=int,default=[0,1])
    a=p.parse_args()
    where,manifest=('spec26','spec26_prefix')if a.stage=='v2'else ('spec26_phase2','spec26_phase2')
    ref={(r['trace'],int(r['depth'])):r for r in csv.DictReader((R/'memory/data/roleproof.v2.csv').open())if r['stage']==a.stage and r['n']=='2'and r['strict']=='0'}
    keys=['measured','bad','unique','exclude_last','must_last','data_last','noise','multi','same_name','exclude_duplicated_slot','dup_total']
    with (C/(a.tag+'.csv')).open('w')as f,(C/(a.tag+'_pcs.csv')).open('w')as g:
        print('trace,depth,one_ea,'+','.join(keys)+',matches_six_totals',file=f)
        print('trace,depth,pc,reg1,reg2,width,ip,measured,events,models,address_set,payload_set',file=g)
        for r in csv.DictReader((R/'inputs'/(manifest+'.csv')).open()):
            name=r['name']
            if name[:3]not in a.select and 'all'not in a.select:continue
            path=R/'scratch/traces'/where/r['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
            inp=extract(path,600000,1800000)
            for depth in a.depth:
                totals,pcs=solve(inp,depth)
                data=[totals[k]for k in keys];reference=ref[name,depth]
                check=[int(reference[k])for k in ['total','bad','exact','last','forced','derived']]
                print(name,depth,len(inp[3]),*data,data[:6]==check,sep=',',file=f,flush=True)
                print(name,depth,data,check,flush=True)
                for q in pcs:print(name,depth,*q,sep=',',file=g)
                g.flush()
if __name__=='__main__':main()
