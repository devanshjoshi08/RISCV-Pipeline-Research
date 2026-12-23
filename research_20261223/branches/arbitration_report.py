from branch_reuse_report import read
from collections import Counter
import sys
arms="LITE FULL HEAD HEAD2 FIRSTTAKEN WEAK ERROR NET PCNET REACH REACH2 ORACLE ORACLE2 IDLE".split()
def report(label):
 data=list(read("arbitration",label))
 cases=sorted(set((d,c) for d,c,r in data))
 print(label,len(cases))
 for b in range(3):
   def get(m=0):
      rows=[sum((r for d,c,r in data if r['base']==b and r['pick']==k and r['slots']>m),Counter()) for k in range(14)]
      for k,r in enumerate(rows):
         assert rows[0]['wrong']-r['wrong']==r['fix']-r['hurt']
      return rows
   x,y=get(),get(1)
   print('base',b,'all',*[x[0][i] for i in "blocks issued n".split()],'multi',*[y[0][i] for i in "blocks issued n".split()])
   print('policy, wrong, work, ignored, reissued, multi_wrong, multi_work, multi_redirect, multi_fix, multi_hurt')
   for name,u,v in zip(arms,x,y):print(name,*[u[i] for i in 'wrong work ignored reissued'.split()],*[v[i] for i in 'wrong work redirect fix hurt'.split()])
   print('weak-net gains',*[sum((r['wrong']*(1 if r['pick']==5 else -1) for ds,c,r in data if ds==d and c==name and r['base']==b and r['pick'] in (5,7))) for d,name in cases])
if __name__=='__main__':
 for label in sys.argv[1:] or ['P']:report(label)
