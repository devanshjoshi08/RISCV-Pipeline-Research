from metal import *
import csv
def main():
 m=Model()
 a=inputs()
 out=csv.writer(__import__('sys').stdout)
 out.writerow(['width','lane','start','n','values','mismatch','max_abs','cache_mismatches','ar1_ms','ar_fixed_ms','prefill_ms'])
 for w in [3,5,8,9]:
  for lane in [0,3,7]:
   x=mx.array(a[:,lane])
   t=16+lane
   base=prefill(m,x[:t])
   ar=base.copy()
   r=perf_counter()
   y=mx.concatenate([m.call(x[t+i:t+i+1],t+i,ar)for i in range(w)])
   mx.eval(y,ar)
   ar1=(perf_counter()-r)*1e3/w
   ar=base.copy()
   r=perf_counter()
   ref=mx.concatenate([m.fixed(x[t+i:t+i+1],t+i,ar,w)for i in range(w)])
   mx.eval(ref,ar)
   arfixed=(perf_counter()-r)*1e3/w
   for n in [2,w]:
    b=base.copy()
    r=perf_counter();g=m.fixed(x[t:t+n],t,b,w)
    mx.eval(g,b)
    elapsed=(perf_counter()-r)*1e3
    d=np.abs(np.asarray(ref)[:n]-np.asarray(g))
    kv=sum(np.count_nonzero(np.asarray(u)[:,:,:t+n]!=np.asarray(v))for qr,qb in zip(ar,b)for u,v in zip(qr,qb))
    out.writerow([w,lane,t,n,d.size,np.count_nonzero(d),d.max(),kv,ar1,arfixed,elapsed])
if __name__=='__main__':main()
