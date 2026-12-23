from pathlib import Path
import sys,hashlib,math
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()))
from integer_loop import *
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def base(m,a,lane,top):
    prefix=mx.array(a[:16,lane])
    kv=padded(m,prefix)
    h=m.body(m.embed(prefix,0),[None]*L)
    prior=ticket_law(m.logits(h[-1:]),top);mx.eval(prior)
    return kv,np.asarray(prior),np.ascontiguousarray(a[16:17,lane])
def draw(c,u):
    x=np.sum(c<=u[...,None],axis=-1)
    low=np.take_along_axis(np.concatenate([np.zeros_like(c[...,:1]),c],axis=-1),x[...,None],-1)[...,0]
    return x,u-low
def step(q,p,tokens,rank,salts):
    # Independent Python integer implementation using recursive rectangle lists.
    Q=np.diff(q.astype(np.int64),axis=1,prepend=0)
    P=np.diff(p.astype(np.int64),axis=1,prepend=0)
    def mass(a,x,base):return math.prod(int(a[base+i,j])for i,j in enumerate(x))
    def rect(X,Y,Z):
        # Cartesian tickets sorted by the pair of child residual flags.
        A,B=X;C,D=Y
        left=min(A,C);right=min(B,D)
        u,v=X if Z==0 else Y
        return ((0,0,left,right),(left,0,u-left,right),(0,right,left,v-right),(left,right,u-left,v-right))
    def decode(cells,z):
        for x,y,m,n in cells:
            if z<m*n:return (x+z//n,y+z%n)
            z-=m*n
        raise AssertionError
    def encode(cells,i,j):
        code=0
        for x,y,m,n in cells:
            if x<=i<x+m and y<=j<y+n:return code+(i-x)*n+j-y
            code+=m*n
        raise AssertionError
    def splitmass(base,x):
        d=len(x)//2
        return [(mass(a,x[:d],base),mass(a,x[d:],base+d))for a in (Q,P)]
    def send(base,x,r):
        assert 0<=r<mass(Q,x,base)
        if r<mass(P,x,base):return x,r
        if len(x)==1:
            d=Q[base]-P[base]
            z=(int(d[:x[0]].clip(min=0).sum())+r-int(P[base,x[0]])+int(salts[base]))%int(d.clip(min=0).sum())
            acc=(-d).clip(min=0).cumsum()
            y=int(np.searchsorted(acc,z,side='right'))
            return (y,),int(Q[base,y])+z-(int(acc[y-1])if y else 0)
        h=len(x)//2
        for rep in range(2):
            q,p=splitmass(base,x)
            u,v=decode(rect(q,p,0),r)
            l,u=send(base,x[:h],u);j,v=send(base+h,x[h:],v)
            x=l+j
            q,p=splitmass(base,x)
            r=encode(rect(q,p,1),u,v)
            if r>=mass(Q,x,base):return x,r
        raise AssertionError
    raw=0
    for i,j in enumerate(tokens):
        assert 0<=rank[i]<Q[i,j]
        raw=raw*int(Q[i,j])+int(rank[i])
    out,r=send(0,tuple(tokens),raw)
    assert 0<=r<mass(P,out,0)
    assert (tuple(tokens)==out)==(raw<mass(P,tokens,0))
    leaves=[send(h,(x,),int(rank[h]))for h,x in enumerate(tokens)]
    return out,r,[a[0][0]for a in leaves],[a[1]for a in leaves]
def audit(m,a,lane,top,seed):
    fn=kernel(m,law=lambda y:ticket_law(y,top))
    pfn=kernel(m,law=lambda y:prefix_law(y,top))
    kv,prior,last=base(m,a,lane,top)
    rng=np.random.default_rng(seed);n=32
    tape=rng.integers(1<<32,size=(n,4,32),dtype='u4')
    init=rng.integers(TICKET,size=(4,H),dtype='i')
    x,r=draw(np.broadcast_to(prior,(4,H,V)),init)
    a=np.zeros(80+32*H,np.int32);a[1]=3;a[3]=n
    a[16:48]=x.ravel();a[48:80]=r.ravel()
    inp=mx.array(np.concatenate([last,x[:3]]).astype(np.int32))
    prev=np.tile(prior,(4,1,1))
    dstate,old,deck=map(mx.array,(a,prev,tape))
    active=checks=deferred=changed=0
    emitted=[];ref=kv
    while len(emitted)<n:
        t=len(emitted);w=min(4,n-t)
        target,nkv=fn(inp,dstate[:1]+16,kv)
        answer=advance(dstate,old,target,deck,1)
        mx.eval(answer,nkv,target)
        ip,nextstate,leaf,leafrank,joint,info=map(np.asarray,answer)
        current=np.asarray(target);a=np.asarray(dstate)
        assert a[0]==t and not nextstate[11] and np.all(current[:w,:,-1]==TICKET)
        trial=ref;cut=0
        for j in range(w):
            ids=mx.concatenate([inp[j:j+1],mx.full((1,H),V,dtype=mx.int32)])
            counts,tref=pfn(ids,offset(16+t+j),trial)
            mx.eval(counts,tref)
            c=np.array(counts)[0].astype(np.int64)
            d=c[:,-1:]
            exact=(c*TICKET+d//2)//d
            assert np.array_equal(exact,current[j])and np.all(np.diff(exact,axis=-1)>=0)
            checks+=exact.size
            trial=tref
            delta=min(j+int(a[1]),3)
            xi=a[16+H*j:16+H*(j+1)];ri=a[48+H*j:48+H*(j+1)]
            y,v,h,b=step(prev[delta],current[j],xi,ri,tape[a[2],j,:H]>>8)
            assert np.array_equal(h,leaf[j])and np.array_equal(b,leafrank[j])
            assert np.array_equal(y,joint[j])and v==sum(int(k)<<(32*i)for i,k in enumerate(info[j,:7]))
            assert 1<=info[j,7]<=57
            active+=1
            if not cut:
                emitted.append(y)
                ref=trial
                if np.any(xi!=y):cut=j+1;changed+=1
        c=cut or w
        assert np.array_equal(nextstate[80:80+len(emitted)*H].reshape(-1,H),emitted)
        assert nextstate[0]==t+c and nextstate[1]==min(c,3) and nextstate[2]==a[2]+1
        for j in range(min(4,n-len(emitted))):
            if j+c<w:
                tok,rr=leaf[j+c],leafrank[j+c];deferred+=1
            else:tok,rr=draw(current[min(j+c,3)],tape[a[2],j,8:16]>>8)
            assert np.array_equal(nextstate[16+H*j:16+H*(j+1)],tok)
            assert np.array_equal(nextstate[48+H*j:48+H*(j+1)],rr)
            if j<3:assert np.array_equal(ip[j+1],tok)
        assert np.array_equal(ip[0],emitted[-1])
        inp,dstate=answer[:2];old=target;prev=current;kv=nkv
    for pair,truth in zip(kv,ref):
        for q,p in zip(pair,truth):assert np.array_equal(np.array(q)[:,:,:16+n],np.array(p)[:,:,:16+n])
    out=np.array(emitted,dtype='i')
    print(top,lane,seed,int(nextstate[2]),active,checks,deferred,changed,digest(out),flush=True)
if __name__=='__main__':
    mx.set_cache_limit(200*1024**2)
    m=Model()
    for top in [0,50]:
        a=inputs()if not top else np.concatenate([inputs()[:1],load('k50','ids')])
        for lane in [1,4]:audit(m,a,lane,top,577891+239*lane+top)
