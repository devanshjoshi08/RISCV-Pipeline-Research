"""Restore algebra and possible one-cycle recovery charge. No new predictor simulations."""
from cost import SHAPES
from pathlib import Path
from random import Random
import csv,sys
def fold(x,w):
 y=0
 while x:
  y^=x&((1<<w)-1);x>>=w
 return y
def rot(x,w,s):
 k=s%w
 return ((x<<k)|(x>>(w-k)))&((1<<w)-1)
def check():
 rng=Random(82081)
 for cfg,shape in SHAPES.items():
  tests=0
  for m,ws in shape:
   mask=(1<<m)-1
   for w in ws:
    for s in range(64):
     for _ in range(8):
      start=rng.getrandbits(m);incoming=rng.getrandbits(s)
      stack=(start<<s)|incoming
      expired=stack>>m
      correct=fold(stack&mask,w)
      got=rot(fold(start,w),w,s)^fold(incoming,w)^rot(fold(expired,w),w,m)
      assert got==correct
      tests+=1
  print(cfg,tests,'exact',file=sys.stderr)
def study():
 out=csv.writer(sys.stdout,lineterminator='\n')
 out.writerow(['corpus','name','miss','n','mpki','cost_pct_3ipc'])
 for corpus,n in [('spec26',1200000),('cbp0_0',1600000)]:
  file=Path('../../branches')/f'replay-{corpus}-64-64-0-0.csv'
  for r in csv.DictReader(file.open()):
   if r['mode']!='same' or r['guard']!='0':continue
   m=int(r['miss'])
   out.writerow([corpus,r['name'],m,n,round(1000*m/n,4),round(300*m/n,3)])
if __name__=='__main__':check();study()
