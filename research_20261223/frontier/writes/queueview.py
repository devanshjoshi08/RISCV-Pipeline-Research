import csv,sys,statistics
from pathlib import Path
def read(p):return list(csv.DictReader(open(p)))
f=sys.argv[1]
cap=int(sys.argv[2]) if len(sys.argv)>2 else 64
post=int(sys.argv[3]) if len(sys.argv)>3 else 0
by={}
ref={(r['trace'],r['mode']):r for r in read('../../memory/data/writecheck.sp1.csv')}
for r in read(f):
 e,p,pt,n,mode=(r[k] for k in ['entries','ports','post','name','mode'])
 if int(e)==cap and int(pt)==post: by[n][mode if int(p) else 'free']=r
 elif e=='0':
  by[n]={'infty':r}
  if (n,'4') in ref:
   assert r['cycles']==ref[n,'4']['cycles'] and r['original']==ref[n,'2']['cycles'] and r['miss']==ref[n,'4']['stmiss']
print(' '*20,' RFOki  DDRki  need%  part%   base  unlim   post    now   enq    end   near   omit   full')
arr=[]
for n,d in by.items():
 a=d['full'];q=lambda k:int(a[k]);c=lambda k:int(d[k]['cycles'])
 val=[1000*q(k)/q('n') for k in ['miss','deep']]+[100*q(k)/max(1,q('miss')) for k in ['need','part']]+[q('n')/c('full')]+[100*(1-c(m)/c('full')) for m in ['infty','free','perfect','rename','retire','l2','dead','old']]
 arr.append(val);print(f'{n[:20]:20s}',*(f'{v:6.2f}' for v in val))
for fn in statistics.mean,statistics.median:print(f'{fn.__name__:20s}',*(f'{fn(a):6.2f}' for a in zip(*arr)))
