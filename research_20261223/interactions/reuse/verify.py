"""Independent exact enumeration of repeated-window backward verification."""
from fractions import Fraction as F
from collections import Counter,defaultdict
ZERO=F(0);ONE=F(1)
def add(c,k,w):
    if w:assert w>0;c[k]+=w
def mass(c):return sum(c.values(),ZERO)
def variation(c,d):
    return sum(abs(c[k]-d[k]) for k in c.keys()|d.keys())/2
def support(d):
    return ((v,p) for v,p in enumerate(d) if p)
def normalize(a):
    s=sum(a);assert s>0
    return tuple(F(v,s) for v in a)
def rows(model,prefix,x):
    return tuple(model[prefix+x[:i]] for i in range(len(x)))
def acceptance(x,q,p):
    z=[ONE]
    for k,v in enumerate(x):
        assert q[k][v]>0
        z.append(min(ONE,z[-1]*p[k][v]/q[k][v]))
    return z
def transitions(x,q,p,standard):
    """Yield accepted count, emitted, retained, transition probability."""
    n=len(x);z=acceptance(x,q,p)
    if z[n]:yield n,x,(),z[n]
    if z[n]==1:return
    if standard:
        # Conventional block coins conditional on the full draft.
        retry=1-z[n]
        for k in reversed(range(n)):
            if not retry:break
            den=ONE-sum(min(z[k]*a,b) for a,b in zip(p[k],q[k]))
            assert den>0
            rest=retry
            for y,a in support(p[k]):
                draw=retry*max(ZERO,z[k]*a-q[k][y])/den
                if draw:
                    assert y!=x[k];yield k,x[:k]+(y,),x[k+1:],draw
                    rest-=draw
            retry=rest
        assert not retry
        return
    todo={():1-z[n]}
    for k in reversed(range(n)):
        if not todo:break
        v=x[k];r=p[k][v]/q[k][v]
        assert z[k]*r<1
        coin=max(ZERO,1-r)/(ONE-z[k]*r)
        assert 0<=coin<=1
        nxt=Counter()
        for tail,w in todo.items():
            add(nxt,(v,)+tail,w*(1-coin))
            if not coin:continue
            pos=[max(ZERO,a-b) for a,b in zip(p[k],q[k])]
            for y,f in support(normalize(pos)):
                assert y!=v
                t=q[k][y]/p[k][y];assert t<1
                cont=max(ZERO,z[k]-t)/(1-t)
                assert 0<=cont<=1
                if cont:yield k,x[:k]+(y,),tail,w*coin*f*cont
                add(nxt,(y,)+tail,w*coin*f*(1-cont))
        todo=nxt
    assert not todo
def fresh(Q,base,x,q,n,m):
    if len(x)==n:
        yield (x,q),m
    else:
        d=Q[base+x]
        for v,p in support(d):yield from fresh(Q,base,x+(v,),q+(d,),n,p*m)
def target(P,L,base=()):
    return Counter({x:m for (x,_),m in fresh(P,base,(),(),L-len(base),ONE)})
def marginal(state):
    """Ordinary draft conditional after integrating out stale latent kernels."""
    full=Counter();pf=defaultdict(Counter);q0=None
    for (x,q),w in state.items():
        full[x]+=w
        for i,v in enumerate(x):pf[x[:i]][v]+=w
        q0=q
    alphabet=range(len(q0[0]))
    laws={pre:normalize([v[i] for i in alphabet]) for pre,v in pf.items()}
    return {(x,rows(laws,(),x)):w for x,w in full.items()}
def expected(P,base,state):
    """Direct accepted prefix masses and residuals, no reversal sampler."""
    out=Counter();passing=Counter()
    for (x,q),w in state.items():
        z=ONE
        for j,v in enumerate(x):
            p=P[base+x[:j]]
            for y,a in support(p):
                add(out,(j,x[:j]+(y,)),w*max(ZERO,z*a-q[j][y]))
            z=min(ONE,z*p[v]/q[j][v])
            passing[j+1,x[:j+1]]+=w*z
        add(out,(len(x),x),w*z)
    assert mass(out)==mass(state)
    return out,passing
def balance(state,full):
    obs=defaultdict(Counter)
    for (x,q),m in state.items():
        for j,v in enumerate(x):obs[x[:j],q if full else q[:j+1]][v]+=m
    for (pre,q),a in obs.items():
        d=q[len(pre)];b=mass(a)
        if any(a[i]!=p*b for i,p in enumerate(d)):return pre,q,a
    return None
def flatten(h):return tuple(v for _,emit in h for v in emit)
class Enumeration:
    def __init__(self,P,Q,L,K,bonus=False,mode='recycle',show=False,labeler=None,tree_cap=0):
        self.P=P;self.Q=Q;self.L=L;self.K=K
        self.bonus=bonus;self.mode=mode;self.show=show
        self.stats=Counter();self.gap=ZERO;self.results=[];self.final=Counter()
        self.latent=None;self.labeler=labeler
        self.calls=ZERO;self.accepts=ZERO;self.main_rows=ZERO
        self.tree_cap=tree_cap;self.tree_extra=ZERO;self.tree_bonus=ZERO
    def run(self):
        groups={():Counter({((),()):ONE})}
        while groups:
            outgoing=defaultdict(Counter)
            for h,retained in groups.items():
                base=flatten(h);n=min(self.K,self.L-len(base));assert n>0
                state=Counter()
                for (x,q),m in retained.items():
                    assert len(x)<=n
                    for path,w in fresh(self.Q,base,x,q,n,m):add(state,path,w)
                assert mass(state)==mass(retained)
                self.calls+=mass(state);self.main_rows+=mass(state)*n
                self.stats['wave_histories']+=1;self.stats['paths']+=len(state)
                causal=balance(state,False)
                full=balance(state,True)
                if causal:self.stats['causal_fail']+=1
                if full:self.stats['full_fail']+=1
                if retained and any(x for x,q in retained):
                    self.stats['reused']+=1
                    if full:self.stats['reused_full_fail']+=1
                self.stats['depth']=max(self.stats['depth'],len(h)+1)
                if full and self.latent is None:self.latent=(h,full)
                if self.mode in ('recycle','redraft'):assert not causal,(h,causal)
                ref,pref=expected(self.P,base,state) if not causal else (None,None)
                mix,upper=expected(self.P,base,marginal(state))
                obs=Counter();actual=Counter()
                for (x,q),w in state.items():
                    p=rows(self.P,base,x);s=ZERO
                    tree=[sorted(range(len(d)),key=lambda a:-d[a])[:self.tree_cap] for d in q[:-1]] if self.tree_cap else []
                    self.tree_extra+=w*sum(len(node)-(x[j] in node) for j,node in enumerate(tree))
                    for k,emit,tail,c in transitions(x,q,p,self.mode in ('standard','redraft')):
                        s+=c
                        assert x[:k]==emit[:k] and (k==n or x[k]!=emit[k])
                        add(obs,(k,emit),w*c)
                        for i in range(1,k+1):actual[i,emit[:i]]+=w*c
                        if self.mode=='redraft':tail=nextq=()
                        elif self.mode=='standard':nextq=q[k+1:]
                        elif self.mode=='blind':tail=x[k+1:];nextq=q[k+1:]
                        elif self.mode=='rebased':nextq=rows(self.P,base+emit,tail)
                        elif self.labeler:nextq=self.labeler(self.P,base,x,q,p,k,emit,tail,w*c)
                        else:nextq=p[k+1:]
                        assert len(nextq)==len(tail)
                        bonus=(self.bonus and k==n and len(base)+n<self.L)
                        if k<len(tree) and emit[-1] in tree[k]:
                            assert tail and nextq and not bonus
                            self.tree_bonus+=w*c
                            tail=tail[1:];nextq=nextq[1:];bonus=True
                        for b,pr in (support(self.P[base+emit]) if bonus else [(None,ONE)]):
                            emitted=emit+(b,) if bonus else emit
                            prefix=base+emitted;prob=w*c*pr
                            if len(prefix)==self.L:add(self.final,prefix,prob)
                            else:add(outgoing[h+((k,emitted),)],(tail,nextq),prob)
                    assert s==1
                assert mass(obs)==mass(state)
                if self.mode in ('recycle','redraft'):
                    assert obs==ref and actual==pref,(h,ref,obs)
                    for t in upper.keys()|actual.keys():assert upper[t]>=actual[t],(h,t,upper[t],actual[t])
                    if self.mode=='redraft':assert mix==ref
                    complete=Counter()
                    for (_,emit),m in obs.items():
                        for suffix,prob in target(self.P,self.L,base+emit).items():
                            add(complete,emit+suffix,prob*m)
                    assert complete==Counter({y:prob*mass(state) for y,prob in target(self.P,self.L,base).items()})
                self.accepts+=mass(actual)
                diff=mass(upper)-mass(actual)
                if diff>0:self.stats['marginal_gap']+=1;self.gap+=diff
                if self.show:self.results.append((h,state,obs,mix,actual,upper))
            groups=outgoing
        assert mass(self.final)==1
        self.truth=target(self.P,self.L)
        self.tv=variation(self.final,self.truth)
        if self.mode in ('recycle','redraft'):assert self.tv==0,(self.final,self.truth)
        return self
def binary(d):return {h:(p,1-p) for h,p in d.items()}
def example():
    P=binary({():F(3,4),(0,):F(1,2),(1,):F(1,2),(0,0):F(3,4),(0,1):F(5,8),(1,0):F(3,4),(1,1):F(1,4)})
    Q=binary({h:F(1,4) if not h else F(3,4) if h==(1,) else F(1,2) for h in P})
    return P,Q
def display():
    P,Q=example()
    for mode in ('recycle','redraft','standard','blind','rebased'):
        e=Enumeration(P,Q,3,3,mode=mode,show=True).run()
        print(mode,'TV',e.tv,'gap',e.gap,'stats',dict(e.stats))
        for y in sorted(e.truth.keys()|e.final.keys()):
            if e.final[y]!=e.truth[y]:print('first control discrepancy',y,e.final[y],'target',e.truth[y]);break
        if mode!='recycle':continue
        for h,state,obs,mix,a,b in e.results:
            if h!=((0,(0,)),):continue
            t=mass(state)
            print('emitted first correction 0',t)
            for (x,q),w in sorted(state.items()):print('retained',*x,'q(first zero)',q[0][0],'q(next zero)',q[1][0],'weight',w/t)
            print('accepted two rows local',sum(m for (k,x),m in a.items() if k==2)/t,'marginal',sum(m for (k,x),m in b.items() if k==2)/t)
            print('joint kernel matches',not balance(state,True),'causally revealed matches',not balance(state,False))
    print('done')
if __name__=='__main__':display()
