"""Tempered low-confidence sampling, one marked position at a time."""
from race import sequence,MDLM,torch,np,mask,race
from marginal import estimate
import csv,sys
def sample(rows,rng):
    return np.array([np.searchsorted(c,rng.random()*c[-1],side='right') for c in (np.cumsum(row,dtype='f8')for row in rows)],dtype='i4')
def run(timeline,rng,rep,model,out):
    T,ct,seed=timeline
    tokens=np.random.default_rng(seed)
    ids=sequence(ct,T);start=int((ids[0]!=mask).sum());history=[];t=0
    while True:
        ix=np.flatnonzero(ids[0].numpy()==mask);m=len(ix)
        if not m:break
        logits=model.head(model.hidden(ids)[0,ix])[:,:mask]
        p=logits.softmax(-1).numpy();r=(logits/.8).softmax(-1).numpy()
        dest=sample(r,tokens);ii=np.arange(m);w=p[ii,dest].astype('f8')
        assert (w>0).all()
        for age in (1,4):
            if t<age or m<2:continue
            old,s0,q0=history[-age];j=np.searchsorted(old,ix)
            assert (old[j]==ix).all()
            # reverse conditional maximal draw, since the target trajectories are sampled first
            s=s0[j]
            wrong=rng.random(m)>s[ii,dest]/r[ii,dest]
            src=dest.copy()
            if wrong.any():
                src[wrong]=sample(np.maximum(s[wrong]-r[wrong],0),rng)
            assert (wrong==(src!=dest)).all()
            v=q0[j,src].astype('f8');o=(~wrong).astype('f8')
            a,pos,cost=race(w,v,o)
            dense=np.minimum(w/w.sum(),v/v.sum())@o
            assert a<=dense+1.e-8
            # Count sparse row evaluations to reveal 1,2,4,8 positions with these same latent token vectors.
            keys=rng.exponential(size=(256,m))
            order=np.sort(keys/w,axis=1)
            nr=[(keys<=order[:,[min(K,m)-1]]).sum(axis=1).mean() for K in [1,2,4,8]]
            for R in (4,8):
                n=min(m,R)
                z=np.zeros(7)
                estimate(w,v,o,m,n,rep,seed*128+t+R*128+age*4096,z)
                assert abs(dense-z[5])<1.e-8
                se=np.sqrt(max(0.,z[6]-z[4]**2)/(rep-1))
                out.writerow([T,ct,seed,t,m,age,R,*['%.10g'%x for x in (w.mean(),dense,a,cost,z[4],se,z[2],n+(m-n)*(1-z[0]),n+(m-n)*(1-z[1]),*nr)]])
        history.append((ix,r,p));history=history[-4:]
        d=(tokens.exponential(size=m)/w).argmin()
        ids[0,int(ix[d])]=int(dest[d]);t+=1
        if t%8==0:sys.stdout.flush()
    from collections import Counter
    gen=ids[0,start:].tolist()
    common=Counter(gen).most_common(1)[0][1]
    ng={k:len(set(tuple(gen[i:i+k]) for i in range(len(gen)-k+1)))/(len(gen)-k+1) for k in (1,2,4)}
    print(seed,len(gen),common,sum(v==50256 for v in gen),*[round(v,5) for v in ng.values()],file=sys.stderr)
if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('T,ct,seed,t,m,age,R,conf,dense,race,rows,dp,se,both,p_rows,q_rows,K1,K2,K4,K8'.split(','))
    model=MDLM();rng=np.random.default_rng(7070)
    for path in [(64,'unconditional',54111),(64,'science',54112),(128,'code',54113),(128,'unconditional',54114)]:
        run(path,rng,256,model,out)
