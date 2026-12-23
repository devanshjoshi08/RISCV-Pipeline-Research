from branch_reuse_report import read
from collections import Counter
import sys
def report(label):
 V=list(read('rehearse',label));modes=sorted(set(r['mode'] for d,c,r in V));print(label,len(V)//max(1,len(modes)))
 for m in modes:
  t=sum((r for d,c,r in V if r['mode']==m),Counter())
  print('mode',m,'hits',t['n'],'misp',t['misp'],'read',t['ran'],'SC-train',t['train'],'GEHL-stale/reads',t['changed'],t['reads'],'GEHL-stale/write',t['stale'],t['write'],'any-stale/jobs',t['stalejob'],t['jobs'])
  if not m:
   print('base',*(f"{k}={100*t[k]/t['n']:.3f}%" for k in 'unsafe train delta pollution scflip tscflip other same quiet proof saved late wide wideerr loose looseerr'.split()))
if __name__=='__main__':
 for label in sys.argv[1:] or ['P','L']:report(label)
