from panel import paths
from two import *
from hashlib import sha256
from collections import defaultdict
from pathlib import Path
from collections import Counter
endpoints=Counter()
active=Counter()
contrib=Counter()
def distribution(q,p,u,x,y,key):
    # Ordered movement of excess source ranks into excess destinations.
    # Usable source is the first TOTAL tickets, including partial classes.
    # Active excess source ranks remain a contiguous prefix.
    assert q[-1]>=TOTAL and p[-1]>=TOTAL
    qi=q.astype(np.int64);pi=p.astype(np.int64)
    def parts(cdf):return np.diff(np.r_[0,cdf])
    a=parts(qi);b=parts(pi)
    src=parts(qi.clip(0,TOTAL));goal=parts(pi.clip(0,TOTAL))
    common=np.minimum(src,b)
    size=TOTAL-common.sum()
    excess=np.maximum(b-a,0).cumsum()
    miss=parts(excess.clip(0,size))
    invalid=max(0,int(size-excess[-1]))
    hist=common+miss
    assert hist.sum()+invalid==TOTAL
    dist=int(np.abs(hist-goal).sum())+invalid
    assert dist%2==0
    tv=dist//2
    active[(int(q[-1])-TOTAL,int(p[-1])-TOTAL,tv,invalid)]+=1
    contrib[(key[0],key[1],key[2],tv,invalid)]+=1
    if tv and active[(int(q[-1])-TOTAL,int(p[-1])-TOTAL,tv,invalid)]==1:
        dif=np.where(hist!=goal)[0]
        print('witness',key,qi[-1],pi[-1],tv,invalid,[(int(k),int(hist[k]),int(goal[k]))for k in dif[:8]],flush=True)
        if os.getenv('ORIGINAL'):
            fn='law-%d-%d-%d-%d.npz'%(int(q[-1])-TOTAL,int(p[-1])-TOTAL,tv,invalid)
            np.savez_compressed(Path(__file__).with_name(fn),q=q,p=p)
def main():
    assert os.environ['MLX_ENABLE_TF32']=='0'
    mx.set_cache_limit(250*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    m=Denoiser(True)
    timed={(int(z['n']),int(z['lane']),z['method']):z['sha']for z in csv.DictReader(open(Path(__file__).with_name('panel.csv')))}
    @mx.compile
    def direct(ids,i):
        h=m(ids[None])[0];a=h[mx.broadcast_to(i,(2,))]
        return law(m.scores(a)[0])
    def lawcheck(ids,i,c):
        x=np.array(direct(mx.array(ids),mx.array(i,dtype=mx.int32)))
        assert c[0]>=0 and np.all(c[1:]>=c[:-1]),(c[0],c[-1],np.diff(c).min())
        endpoints[int(c[-1])-TOTAL]+=1
        if not os.getenv('ORIGINAL'):assert int(c[-1])==TOTAL
        assert np.array_equal(x,c),(i,np.sum(x!=c))
    for n in [64,128]:
        grid=mx.arange(n,dtype=mx.int32)
        for method in ('joined','furthest'):
            first,_,step=map(mx.compile,create(m,n,method,True))
            for lane in [8,10]:
                (ids,w,u,e),total,rest=case(tok,n,lane,776529)
                state=np.array(ids).copy();pos=np.array(w);coins=np.array(u)
                assert set(np.where(state==MASK)[0])==set(pos[:total+rest]) and len(set(pos[:total+rest]))==total+rest
                now,t,q=first(ids,w,u)
                base=np.array(direct(ids,w[0]));state[pos[0]]=np.searchsorted(base,coins[0],side='right')
                lawcheck(np.array(ids),pos[1],np.array(q))
                assert np.array_equal(state,np.array(now))
                j=1;count=1;reject=0;alter=0
                while j<total:
                    out,cur,z,p,h,xt,yt,bt=step(now,t,q,w,u,e)
                    mx.eval(out,cur,z,p,xt,yt,bt)
                    prior=np.array(q);cand=np.array(p)
                    x=int(np.searchsorted(prior,coins[j],side='right'))
                    assert xt.item()==x and state[pos[j]]==MASK
                    hypo=state.copy();hypo[pos[j]]=x
                    for k,row in enumerate(cand):
                        lawcheck([state,hypo,hypo,state][k],pos[j+[0,1,2,1][k]],row)
                    a=np.diff(np.r_[0,prior.astype('int64')]);b=np.diff(np.r_[0,cand[0].astype('int64')])
                    r=int(coins[j])-int(a[:x].sum())
                    y=x
                    if r>=b[x]:
                        off=np.clip(a-b,0,None)[:x].sum()+r-b[x]
                        y=int(np.searchsorted(np.clip(b-a,0,None).cumsum(),off,side='right'));reject+=1
                    assert y==yt.item()
                    distribution(prior,cand[0],coins[j],x,y,(n,lane,method,j))
                    state[pos[j]]=y
                    hit=(y==x and j+1<total)
                    if hit:
                        v=np.searchsorted(cand[1],coins[j+1],side='right')
                        assert bt.item()==v
                        state[pos[j+1]]=v
                    expected=cand[2 if hit else (1 if method=='furthest' else 3)]
                    assert np.array_equal(np.array(z),expected) and np.array_equal(state,np.array(out))
                    j+=1+hit;count+=1
                    assert cur.item()==j
                    if count%5==0 or not hit:
                        # Destroy unconsumed tickets, including the bonus on a miss.
                        zz=mx.where(mx.arange(u.size)>=j,u^(TOTAL-1),u)
                        tw=step(now,t,q,w,zz,e)
                        assert all(np.array_equal(np.array(x),np.array(y))for x,y in zip((out,cur,z),tw[:3]))
                        alter+=1
                    now,t,q=out,cur,z
                if rest:
                    idx=pos[total:total+rest]
                    state[idx]=np.array(mx.argmax(m.scores(m(mx.array(state)[None])[0,mx.array(idx)]),axis=-1))
                sha=sha256(state.tobytes()).hexdigest()
                if os.getenv('ORIGINAL'):assert sha==timed[n,lane,method]
                print(n,lane,method,total,rest,count,reject,alter,sha,flush=True)
    print('cdf endpoints',sorted(endpoints.items()))
    print('active transitions',sorted(active.items()))
    print('by lane',sorted(contrib.items()))
if __name__=='__main__':main()
