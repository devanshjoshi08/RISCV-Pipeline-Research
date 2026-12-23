"""Two-product-law GPU comparisons, preserving original model and AR functions."""
import sys
from direct_gpu import *
def setup(h):
 f=Flat(h)
 m=f.m
 m.advance=f.advance
 verify=m.verify
 def wrapped(a,q,p,deck,mode,result):
  if mode!=3:return verify(a,q,p,deck,mode,result)
  name='exact'if h==8 else'exact9'
  orig=getattr(m,name)
  setattr(m,name,f.oracle if h==8 else lambda *args:f.oracle(*args)[:2])
  verify(a,q,p,deck,mode,result)
  setattr(m,name,orig)
 m.verify=wrapped
 return f
def run(h,top,n,seed):
 f=setup(h);m=f.m
 m.arms=[('ar1x4',-1,4),('ar2',-2,1),('ar2x4',-2,4),('independent',0,0),('joint',1,0),('flat',3,0)]
 sys.argv=['flat_loop.py',str(n),str(18 if h==8 else 12),str(seed),str(top)]
 m.main()
 print(h,top,*f.freq[1:14],sep=',',file=sys.stderr)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
