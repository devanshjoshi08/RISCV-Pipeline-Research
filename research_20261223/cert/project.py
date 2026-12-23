"""Test wider projections and fixed single-input address multipliers, two-GPR only."""
from roles import C,R,csv,extract,catalog,hashlib,Counter,argparse
from math import gcd
from collections import defaultdict
from functools import lru_cache
@lru_cache(maxsize=4096)
def options32(d,bits):
    # The input may use 32-bit addressing, so constrain with at most 32 bits.
    d&=0xffffffff
    mask=(1<<bits)-1
    result={k:{(d*pow(k,-1,1<<bits))&mask}for k in (1,3,5,9)}
    for c in (2,4,8):
        if d%c:continue
        result[c]={(d//c+i*((1<<32)//c))&mask for i in range(c)}
    return result
def constrain(u,v,one,signals,bits):
    if u==v:return {0},{}
    if u not in signals or v not in signals:return None,{}
    assert u%256==v%256
    a,b=signals[u],signals[v]
    choices={};legal=None
    # Keep one static representative per distinct low-32 witness delta.
    # Dropping witnesses weakens consistency tests, never strengthens them.
    observed=set()
    for pc in sorted(a.keys()&b.keys()&one):
        d=(a[pc]-b[pc])&0xffffffff
        if d in observed:continue
        observed.add(d)
        opts=options32(d,bits)
        candidates=set().union(*opts.values())
        legal=candidates if legal is None else legal&candidates
        choices[pc]=opts
        if len(choices)>=3:break
    return legal,choices
def permits(a,b,source,da,dv,xx,yy,mod):
    if source<0 and dv:return False
    if source==0:
        if xx is not None and dv%mod not in xx:return False
        xx=(dv%mod,)
    if source==1:
        if yy is not None and dv%mod not in yy:return False
        yy=(dv%mod,)
    if not a:xx=(0,)
    if not b:yy=(0,)
    if xx is None and yy is None:return da%gcd(a,b,mod)==0
    if xx is None:return any((da-b*y)%gcd(a,mod)==0 for y in yy)
    if yy is None:return any((da-a*x)%gcd(b,mod)==0 for x in xx)
    return any((da-a*x-b*y)%mod==0 for x in xx for y in yy)
def arc(model,events,mod):
    # Necessary per-site conditions. Never require a missing operand to be zero.
    src,(a,b)=model
    # Scale 1 for every witness is a legal assignment. Certify it cheaply
    # when the recorded EA deltas satisfy the store with no other choice.
    if all(permits(a,b,src,da,dv,*fast,mod) for da,dv,obs,fast in events if fast is not None) and all(z[3] is not None for z in events):return True
    coeff={}
    changed=True
    while changed:
        changed=False
        for da,dv,obs,fast in events:
            domains=[]
            for allowed,sites in obs:
                for pc,ways in sites.items():
                    if pc in coeff:
                        available=set().union(*(ways.get(c,())for c in coeff[pc]))
                        allowed=available&allowed
                domains.append(allowed)
            for i,(_,sites)in enumerate(obs):
                if not sites:continue
                ok=set()
                for x in domains[i]:
                    fixed=domains.copy();fixed[i]=(x,)
                    if permits(a,b,src,da,dv,*fixed,mod):ok.add(x)
                if not ok:return False
                for pc,ways in sites.items():
                    k={j for j,v in ways.items() if v&ok}
                    if pc in coeff:k&=coeff[pc]
                    if not k:return False
                    if coeff.get(pc)!=k:changed=True;coeff[pc]=k
    return True
def solve(inp,name,ref,depth):
    desc,hist,freq,one,signals,duplicates,multi=inp
    stats=Counter()
    @lru_cache(maxsize=8192)
    def limited(u,v,bits):return constrain(u,v,one,signals,bits)
    for position,(pc,h) in enumerate(sorted(hist.items(),key=lambda p:-len(p[1]))):
        ids,ip,width=desc[pc]
        n=freq[pc]
        if not n:continue
        stats['total']+=n
        if pc in multi or ids[0]==ids[1]:
            stats['dropped']+=n
            continue
        if position%100==0 or position<5:print('site',position,name,hex(pc),len(h),options32.cache_info(),flush=True)
        bits=min(width*8,32);mod=1<<bits
        order=lambda x:int.from_bytes(x.to_bytes(width,"little"),"big")
        events=[[],[]];prior=set()
        live=[catalog(ip),catalog(ip)]
        vals=[order(y)for _,y,_,_ in h]
        for i,(x,y,p,q)in enumerate(h):
            for j in range(max(0,i-depth),i):
                xx,yy,t,u=h[j]
                pair=(limited(p,t,bits),limited(q,u,bits))
                if any(z[0]==set()for z in pair):stats['inconsistent_inputs']+=1
                da=(x-xx)%mod;delta=(y-yy,vals[i]-vals[j])
                # Bound per-PC arc propagation work. All pairs still pass the local filter.
                if len(events[0])<48 and (pair[0][1]or pair[1][1]):
                    signature=(da,delta,tuple((tuple((pc0,tuple(sorted((k,tuple(sorted(v)))for k,v in w.items())))for pc0,w in obs.items()) if obs else bool(dom is not None))for dom,obs in pair))
                    if signature not in prior:
                        prior.add(signature)
                        quick=[]
                        for dom,obs in pair:
                            if not obs:quick.append(dom);continue
                            chosen=next(iter(obs.values()))[1]
                            if not all(w[1]==chosen for w in obs.values()):quick=None;break
                            quick.append(chosen)
                        for m in range(2):events[m].append((da,delta[m],pair,quick))
                for m,dv in enumerate(delta):
                    live[m]={(s,(a,b))for s,(a,b)in live[m] if permits(a,b,s,da,dv,pair[0][0],pair[1][0],mod)}
            if not any(live):break
        def count(m,prefix):
            if not m:
                stats[prefix+'_bad']+=n
                return
            masks={int(a!=0)+2*int(b!=0)for s,(a,b)in m}
            stats[prefix+'_last']+=n*(not any(k&2 for k in masks))
            stats[prefix+'_unique']+=n*(len(masks)==1)
            stats[prefix+'_data']+=n*({s for s,_ in m}=={1})
            stats[prefix+'_models']+=len(m)
            stats[prefix+'_require_last']+=n*all(k&2 for k in masks)
        merged=live[0]|live[1]
        count(live[0],'little')
        count(merged,'wide')
        tight={m for order_id in range(2) for m in live[order_id] if not events[order_id] or arc(m,events[order_id],mod)}
        assert tight<=merged
        count(tight,'fixed')
        stats['shrunk']+=n*(len(tight)<len(merged))
    assert stats['total']==int(ref['total'])
    keys=['total','dropped','inconsistent_inputs','shrunk']
    for a in ['little','wide','fixed']:keys.extend(a+'_'+b for b in ['bad','last','unique','data','models','require_last'])
    return ['trace','depth','ref_last','ref_unique','ref_data',*keys],[name,depth,ref['last'],ref['exact'],ref['derived'],*(stats[k]for k in keys)]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='wide')
    p.add_argument('--depth',type=int,default=1)
    p.add_argument('--select',nargs='+',default=['706','707','708','727','777'])
    p.add_argument('--stage',default='v2')
    a=p.parse_args()
    where,manifest=('spec26','spec26_prefix')if a.stage=='v2'else ('spec26_phase2','spec26_phase2')
    reference={r['trace']:r for r in csv.DictReader((R/'memory/data/roleproof.v2.csv').open())if r['stage']==a.stage and r['n']=='2'and r['depth']==str(a.depth)and r['strict']=='0'}
    with (C/(a.tag+'.csv')).open('w')as f:
        first=True
        for r in csv.DictReader((R/'inputs'/(manifest+'.csv')).open()):
            name=r['name']
            if name[:3]not in a.select and 'all'not in a.select:continue
            path=R/'scratch/traces'/where/r['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
            inp=extract(path,600000,1800000)
            header,data=solve(inp,name,reference[name],a.depth)
            if first:print(*header,sep=',',file=f);first=False
            print(*data,sep=',',file=f,flush=True);print(*data,flush=True)
if __name__=='__main__':main()
