from tickets import *
def main():
 m=Model();a=inputs()
 out=csv.writer(sys.stdout)
 out.writerow(['lane','prefix','width','first_mismatch','second_mismatch','cache_mismatch','ms'])
 for lane in [0,3,7]:
  t=16+lane;x=mx.array(a[:,lane]);base=prefill(m,x[:t]);records={}
  for w in [1,2,3,4,5,6,7,8,9,12,16]:
   n=min(2,w)
   times=[]
   for i in range(5):
    c=base.copy()
    start=perf_counter()
    s=m.fixed(x[t:t+n],t,c,w)
    cut=distribution(s);mx.eval(c,cut)
    times.append(1000*(perf_counter()-start))
   y=np.asarray(cut)
   z=np.stack([np.asarray(v)[:,:,t:]for row in c for v in row])
   records[w]=(y,z,np.median(times[1:]))
  ar,ac,_=records[2]
  for w,(y,z,d)in records.items():
   out.writerow([lane,t,w,(ar[0]!=y[0]).sum(),(ar[1]!=y[1]).sum()if w>1 else -1,(ac[:,:,:,:z.shape[3]]!=z).sum(),d])
if __name__=='__main__':main()
