import csv,statistics as st,sys
from collections import defaultdict,Counter
def read(file):
 x={}
 for r in csv.DictReader(open(file)):
   k=(r.pop('trace'),r.pop('gen'),int(r.pop('seed')),r.pop('model'))
   assert k not in x
   x[k]=z=Counter({k:int(v) for k,v in r.items()})
   z['net']=z['prior']-z['miss']
 return x
def display(x,case=None):
 for g in sorted({g for n,g,s,m in x}):
   totals=defaultdict(Counter)
   for (n,t,s,m),d in x.items():
     if t==g and (not case or n==case):totals[s,m].update(d)
   choices=sorted({m for s,m in totals});base=st.mean(d['prior'] for (s,m),d in totals.items() if m in ('ref','base'))
   print(g,case or 'all','base',round(base,1))
   for m in choices:
     items=[d for (s,mode),d in totals.items() if mode==m]
     avg=lambda k:st.mean(z[k] for z in items)
     d=[z['net'] for z in items];net=base-avg('miss')
     print('%14s %+.1f ±%3.0f [%+4d;%+4d] writes %6.0f | blocked %5.0f rerouted %5.0f contrast %5.0f'%(m,net,st.stdev(d) if len(d)>1 else 0,min(d),max(d),avg('write'),avg('blocked'),avg('overridden'),avg('separable')))
if __name__=='__main__':
 for f in sys.argv[1:]:display(read(f))
