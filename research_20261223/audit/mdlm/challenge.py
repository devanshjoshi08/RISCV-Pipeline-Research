from panel import paths
from two import *
from hashlib import sha256
import datetime
def batch(f,k):
    def unroll(ids,t,w,u):
        for i in range(k):ids,t=f(ids,t,w,u)
        return ids,t
    return mx.compile(unroll)
def sequence(m,f,inp,k):
    (ids,w,u,end),total,rest=inp
    start=time.perf_counter()
    t=mx.array(0,dtype=mx.int32)
    for j in range(total//k):
        ids,t=f[k](ids,t,w,u)
        mx.async_eval(ids,t)
    for j in range(total%k):ids,t=f[1](ids,t,w,u)
    if rest:
        idx=w[total:total+rest]
        v=mx.argmax(m.scores(m(ids[None])[0,idx]),axis=-1).astype(mx.int32)
        ids=ids.at[idx].add(v-MASK)
    mx.eval(ids)
    out=np.array(ids);elapsed=1000*(time.perf_counter()-start)
    assert t.item()==total
    return out,total+int(rest>0),elapsed
def main():
    assert os.environ['MLX_ENABLE_TF32']=='0'
    mx.set_cache_limit(320*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'));m=Denoiser(True)
    o=csv.writer(sys.stdout);o.writerow(['n','lane','method','passes','ms','sha'])
    for n in (64,128):
        ar2=create(m,n,'ar2',True)[1]
        ar={k:batch(ar2,k)for k in [1,4]}
        fn={s:create(m,n,s)for s in ['joined','furthest','ar1','serial2']}
        for lane in [4,11,10,9,8]:
            inp=case(tok,n,lane,776529)
            if lane==4:
                (ids,w,u,e),_,_=inp
                inp=(ids,w,u,mx.array(5,dtype=mx.int32)),5,0
                inp=(mx.where(ids==MASK,0,ids),w,u,mx.array(5,dtype=mx.int32)),5,0
            arms=[*fn,'ar2u4','ar2u1']
            random.Random(524318+n*lane).shuffle(arms)
            results={}
            for name in arms:
                if name.startswith('ar2'):
                    val,c,t=sequence(m,ar,inp,int(name[-1]))
                else:val,c,t=run(m,fn[name],name,inp,8)
                stamp=sha256(val.tobytes()).hexdigest()
                results[name]=c,stamp
                o.writerow([n,lane,name,c,t,stamp]);sys.stdout.flush()
            assert results['ar2u1']==results['ar2u4']
            assert results['joined']==results['serial2']
            print(n,lane,datetime.datetime.now(datetime.timezone.utc),file=sys.stderr,flush=True)
if __name__=='__main__':main()
