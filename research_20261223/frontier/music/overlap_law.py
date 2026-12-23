"""Support and exact-head agreement at every position actually reached.
Work after the first correction in a wave is excluded. Estimates over the
law of the unobserved source rank use independent samples.
"""
import numpy as np
import csv,sys
class Collect:
 def __init__(self,module,top,lane,seed,out):
  self.module=module;self.top=top;self.lane=lane;self.out=out
  self.rng=np.random.default_rng(130077+seed+lane)
  self.orig=module.advance
 def score(self,pc,qc,x,frame,wave,slot,n=1024):
  t=1<<24
  p=np.diff(pc,axis=-1,prepend=0)
  q=np.diff(qc,axis=-1,prepend=0)
  h=len(x)
  assert (q[np.arange(h),x]>0).all()
  zero=(p[np.arange(h),x]==0).sum()
  both=np.prod(np.minimum(p,q).sum(-1)/t)
  liveq=np.prod(np.where(p>0,q,0).sum(-1)/t)
  livep=np.prod(np.where(q>0,p,0).sum(-1)/t)
  # Condition on every head being on shared support before sampling.
  # Never evaluate a 0/0 likelihood ratio.
  mass=np.where(p>0,q,0).cumsum(-1)
  joint=0.
  if liveq:
   ratio=np.ones(n)
   for a,b,c in zip(p,q,mass):
    i=np.searchsorted(c,self.rng.integers(int(c[-1]),size=n),side='right')
    ratio*=a[i]/b[i]
   joint=liveq*np.minimum(ratio,1).mean()
  self.out.writerow([self.top,self.lane,frame,wave,slot,int(zero),both,joint,liveq,livep,min(liveq,livep)])
 def advance(self,state,old,new,tape,mode):
  result=self.orig(state,old,new,tape,mode)
  self.module.mx.eval(state,old,new,result)
  a=np.asarray(state);b=np.asarray(result[1])
  x=a[16:16+4*self.module.H].reshape(4,-1)
  for i in range(int(b[0]-a[0])):
   self.score(np.asarray(new)[i],np.asarray(old)[min(3,i+a[1])],x[i],int(a[0])+i,int(a[2]),i)
  return result
def collect(model,top=0):
 if model==9:
  import nine_loop as m
  count,start,seed=8,12,127788 if top else 124527
  a=m.histories(top)
  net=m.Nine()
  kernel=net.kernel(lambda y:m.cdf(y,top))
 else:
  import integer_loop as m
  count,start,seed=12,18,103219 if top else 441277
  a=m.inputs() if not top else np.concatenate([m.inputs()[:1],m.load('k50','ids')])
  net=m.Model()
  fn=m.kernel(net,law=lambda y:m.ticket_law(y,top))
 out=csv.writer(sys.stdout)
 out.writerow('top,lane,frame,wave,slot,zero,independent,joint_mc,shared_q,shared_p,ceiling'.split(','))
 for lane in range(start,start+count):
  if model==9:
   y,kv,warm,enc=net.init(lane,a[:16,lane])
   prior=m.cdf(y[-1:],top)
   def fn(ids,pos,kv):return kernel(ids,pos+(warm-16),kv,*enc)
   args=[warm]
  else:
   x=m.mx.array(a[:16,lane]);kv=m.padded(net,x)
   hidden=net.body(net.embed(x,0),[None]*m.L)
   prior=m.ticket_law(net.logits(hidden[-1:]),top);args=[]
  last=np.ascontiguousarray(a[16:17,lane])
  capture=Collect(m,top,lane,seed,out)
  m.advance=capture.advance
  row=m.play_int(fn,kv,np.asarray(prior),last,seed+lane*233,1,0,*args,n=32,check=False)
  m.advance=capture.orig
  name=('nine' if model==9 else 'ranked')+('50'if top else '')+'.csv'
  with open(name) as ref:
   hit=next(r for r in csv.DictReader(ref) if int(r['lane'])==lane and r['arm']=='joint')
   assert row[3:6]==tuple(int(hit[k])for k in ['waves','corrections','changes'])
if __name__=='__main__':collect(*map(int,sys.argv[1:]))
