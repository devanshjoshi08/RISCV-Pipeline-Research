import csv,statistics as st,sys
from collections import defaultdict,Counter
def read(path):
 out={}
 for r in csv.DictReader(open(path)):
   k=(r.pop('trace'),r.pop('gen'),int(r.pop('seed')),int(r.pop('shift')))
   assert k not in out
   r.pop('digest')
   out[k]=d=Counter({k:int(x) for k,x in r.items()})
   d['gain']=d['prior']-d['miss']
 return out
def report(path):
 x=read(path)
 for g in sorted({g for n,g,s,p in x}):
   z=defaultdict(Counter)
   for (n,t,s,p),r in x.items():
     if g==t:z[s,p].update(r)
   nom=[r for (s,p),r in z.items() if p==0]
   pert=[r for (s,p),r in z.items() if p==1]
   mean=lambda k,w=nom:st.mean(r[k] for r in w)
   sd=lambda k,w=nom:st.stdev(r[k] for r in w) if len(w)>1 else 0
   a=[r['gain'] for r in pert]
   b=z[0,0]
   print('%10s nom %6d/%.0f avg %.1f sd%.1f alloc %.1f / %.1f eligible flip %.2f%% repeat %.3f samephase %.3f d63 %d d62or64 %d'%(g,b['miss'],mean('total'),mean('miss'),sd('miss'),mean('alloc'),mean('choice'),100*mean('flip')/mean('choice'),mean('equal')/mean('pairs'),mean('samephase')/mean('pairs'),mean('exact63'),mean('near63')))
   print('%10s shifted mean drift %.1f gain %+.1f sd%.1f range %+d..%+d'%('',mean('drift',pert),mean('gain',pert),sd('gain',pert),min(a),max(a)))
if __name__=='__main__':
 for p in sys.argv[1:]:report(p)
