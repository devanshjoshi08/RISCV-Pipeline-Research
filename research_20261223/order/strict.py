"""Compare compiled laws for every observed proposal against compiled sequential calls."""
from two import *
import hashlib
def test(m,n,lane,style):
    (ids,w,u,end),total,rest=a=case(Tokenizer.from_file(str(work/'tokenizer.json')),n,lane,971181)
    @mx.compile
    def golden(ids,i,j):
        x=m(ids[None])[0]
        return law(m.scores(mx.stack([x[i],x[j]])))
    @mx.compile
    def direct(ids,i,s):
        x=m(ids[None])[0]
        row=law(m.scores(mx.stack([x[i],x[i]]))[0])
        return row,locate(row,s)
    first,_,wave=[mx.compile(f)for f in create(m,n,style,True)]
    c=0
    def same(x,y,tag):
        nonlocal c
        x=np.array(x);y=np.array(y)
        if x.shape[-1:]==(MASK,):
            assert np.all(x[...,0]>=0) and np.all(x[...,-1]==TOTAL) and np.all(np.diff(x,axis=-1)>=0)
        if not np.array_equal(x,y):raise AssertionError((tag,n,lane,c,np.sum(x!=y),np.max(np.abs(x-y))))
        c+=x.size
    p=golden(ids,w[0],w[1])
    now,t,q=first(ids,w,u)
    same(q,p[1],'init')
    same(now[w[0]],locate(p[0],u[0]),'first')
    ids=now
    count=steps=1
    while steps<total:
        i,j,k=w[t],w[t+1],w[t+2]
        nxt,at,z,p,h,x,y,b=wave(ids,t,q,w,u,end)
        mx.eval(nxt,at,z,p,x,y,b)
        p0=golden(ids,i,j)
        same(p0[0],p[0],'current')
        d,dx=direct(ids,i,u[t]);same(d,p[0],'direct')
        trial=mx.where(mx.arange(n)==i,x,ids)
        p1=golden(trial,j,k)
        same(p1[0],p[1],'bonus')
        if style=='joined':
            same(p0[1],p[3],'after fail');same(p1[1],p[2],'after success')
        v=u[t].item();px=x.item();a0=np.asarray(q);a1=np.asarray(p[0])
        assert np.searchsorted(a0,v,side='right')==px
        num=np.diff(np.r_[0,a0]);den=np.diff(np.r_[0,a1])
        rank=v-a0[px]+num[px]
        expected=px
        if rank>=den[px]:
            r=np.maximum(num-den,0)[:px].sum()+rank-den[px]
            expected=np.searchsorted(np.maximum(den-num,0).cumsum(),r,side='right')
        assert expected==y.item()==nxt[i].item()
        hit=(expected==px and steps+1<total)
        steps+=1+hit
        assert at.item()==steps
        if hit:
            same(b,nxt[j],'committed')
            same(b,locate(p1[0],u[t+1]),'sampled')
        same(z,p1[1]if hit else p0[1],'next')
        ids,t,q=nxt,at,z;count+=1
    if rest:
        idx=w[total:total+rest]
        val=mx.argmax(m.scores(m(ids[None])[0,idx]),axis=-1).astype(mx.int32)
        ids=ids.at[idx].add(val-MASK);count+=1
    release,k,_=run(m,create(m,n,style),style,a,12,False)
    same(ids,release,'release')
    assert k==count
    print(n,lane,style,count,c,hashlib.sha256(release.tobytes()).hexdigest(),flush=True)
    return release
if __name__=='__main__':
    mx.set_cache_limit(180*1024**2)
    m=Denoiser(True)
    for n in [64,128]:
        for lane in [1,3]:
            s=test(m,n,lane,'joined')
            t=test(m,n,lane,'serial2')
            assert np.array_equal(s,t)
