from packed import *
from datetime import datetime,timezone
from pathlib import Path
def packed(m,f,method,data):
    (x,w,u,e),inp=data
    total=max(v[1]for v in inp)
    end=np.array([v[1]for v in inp])
    start=time.perf_counter()
    ar,first,wave=f
    t=mx.zeros((2,),dtype=mx.int32)
    if method=='pairAR':
        for j in range(total):
            x,t=ar(x,t,w,u,e)
            if (j+1)%8==0:mx.async_eval(x,t)
        calls=total
    else:
        x,t,q=first(x,t,w,u,e);calls=1
        left=total-1
        while left>0:
            cap=min(8,(left+1)//2)
            for _ in range(cap):
                x,t,q=wave(x,t,q,w,u,e);calls+=1
                if cap>1:mx.async_eval(x,t,q)
            left=int(np.max(end-np.array(t)))
    ys=[]
    for b,(_,k,rest)in enumerate(inp):
        z=x[b]
        if rest:
            idx=w[b,k:k+rest]
            y=mx.argmax(m.scores(m(z[None])[0,idx]),axis=-1).astype(mx.int32)
            z=z.at[idx].add(y-MASK)
        ys.append(z)
    out=mx.stack(ys);mx.eval(out)
    a=np.array(out)
    ms=(time.perf_counter()-start)*1000
    assert np.array_equal(np.array(t),end)
    return a,calls,ms

def main():
    m,tok=context()
    path=Path(__file__).with_name('patched')/'panel.csv'
    expected={(int(z['n']),int(z['lane']),z['method']):z['sha']for z in csv.DictReader(open(path))}
    out=csv.writer(sys.stdout);out.writerow(['n','pair','r','order','method','calls','ms','wall_utc','sha0','sha1'])
    for n in (64,128):
        f=build(m,n)
        arms={'soloAR':create(m,n,'ar2'),'soloJoined':create(m,n,'joined')}
        order=[(8,9),(10,11)]
        for r in (-1,0,1):
            for pair in ([(10,11)] if r==-1 else order[::1-2*r]):
                data=make(tok,n,pair)
                methods=[*arms,'pairAR','pairJoined']
                random.Random(1281*n+727*r+pair[0]).shuffle(methods)
                for k,method in enumerate(methods):
                    tag='ar2' if method.endswith('AR') else 'joined'
                    if method in arms:
                        a=[];c=ms=0
                        for v in data[1]:
                            x,y,z=run(m,arms[method],tag,v,8)
                            c+=y-int(v[2]>0);ms+=z;a.append(x)
                    else:a,c,ms=packed(m,f,method,data)
                    sha=[sha256(x.tobytes()).hexdigest()for x in a]
                    assert sha==[expected[n,lane,tag] for lane in pair],(n,pair,r,method,sha)
                    out.writerow([n,pair[0],r,k,method,c,ms,datetime.now(timezone.utc),*sha]);sys.stdout.flush()
                print(n,r,pair,datetime.now(timezone.utc),file=sys.stderr,flush=True)
if __name__=='__main__':main()
