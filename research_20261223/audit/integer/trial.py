from replay import *
from datetime import datetime,timezone
def fused(fn):
    @mx.compile
    def pack(x,k,base,deck):
        pad=mx.full((1,H),V,dtype=mx.int32)
        words=[]
        for j in range(4):
            prefix,k=fn(mx.concatenate([x,pad]),base+j,k)
            x=direct_ticket(prefix,deck[j])
            words.append(x)
        return x,k,mx.concatenate(words)
    return pack
def run4(fn,kv,last,seed):
    begin=perf_counter()
    v=mx.array(last)
    u=mx.array(np.random.default_rng(seed).integers(TICKET,size=(32,H),dtype='i'))
    got=[]
    for j in range(0,32,4):
        v,kv,w=fn(v,kv,offset(j+16),u[j:j+4]);got.append(w);mx.async_eval(v,kv,w)
    out=mx.concatenate(got);mx.eval(out,kv)
    slots=np.asarray(out).copy()
    return (perf_counter()-begin)*1e3,32,slots
def main():
    mx.set_cache_limit(200*1024**2)
    m=Model()
    seq=[inputs(),np.concatenate([inputs()[:1],load('k50','ids')])]
    out=csv.writer(sys.stdout);out.writerow('top,history,lane,seed,order,method,ms,calls,sha'.split(','))
    for top in [0,50,200]:
        fn=kernel(m,law=lambda y:ticket_law(y,top))
        pf=kernel(m,law=lambda y:prefix_law(y[:1],top))
        un=fused(pf)
        cases=[(i,v)for i in ([0,1]if top!=200 else [1])for v in (1,4,6,9)]
        random.Random(149403+top).shuffle(cases)
        for history,lane in [(1,11),*cases]:
            kv,prior,last=base(m,seq[history],lane,top)
            seed=577891+239*lane+top
            arms=['AR2','ARfast','ARu4','independent','joint','fresh']
            random.Random(41899+lane+history*1803+top*17).shuffle(arms)
            hashes={}
            for ix,arm in enumerate(arms):
                if arm=='ARu4':
                    ms,count,s=run4(un,kv,last,seed)
                else:
                    mode={'independent':0,'joint':1,'fresh':2}.get(arm,-2)
                    g=(-4 if arm=='ARfast'else 4)if mode<0 else 0
                    r=play_int(pf if g<0 else fn,kv,prior,last,seed,mode,g)
                    ms,count,s=r[0],r[3],r[-1]
                hashes[arm]=digest(s)
                out.writerow([top,history,lane,seed,ix,arm,ms,count,hashes[arm]]);sys.stdout.flush()
            assert hashes['AR2']==hashes['ARfast']==hashes['ARu4']
            print(top,history,lane,datetime.now(timezone.utc),file=sys.stderr,flush=True)
if __name__=='__main__':main()
