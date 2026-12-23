from pathlib import Path
from collections import Counter
import csv,sys
here=Path(__file__).resolve().parents[1]
f=here.parent/'branches/temp/ng_site/int_1_0.lag64.csv'
pc=0xfffff0d8f184
pred={int(r['macro']):r for r in csv.DictReader(f.open()) if int(r['pc'],16)==pc}
rows=[];prior=None
for r in csv.DictReader((here/'.build/heap.csv').open()):
 r={k:int(v) for k,v in r.items()}
 p=pred[r['n']];assert int(p['taken'])==r['taken']
 r['wrong']=int(p['prediction'])!=r['taken']
 r['chain']=r['prev_node']==r['node']
 r['prior_rank']=prior['rank'] if prior else -1
 r['gap']=r['n']-r['prev_source']
 prior=r;rows.append(r)
roi=[r for r in rows if r['n']>400000]
if __name__=='__main__':
 for t in [roi,[r for r in roi if r['wrong']]]:
  print('N',len(t),'zero',sum(r['taken']for r in t),'chain',sum(r['chain']for r in t))
  for key in ('rank','slot','link'):
   f={'rank':'rank','slot':'value','link':'next'}[key]
   print(key,'valid',sum(r[key+'addrprev']==r[f] and r[key+'nprev']>0 for r in t),'pcs',Counter(hex(r[key+'pcprev']) for r in t).most_common(5))
   print('ages',[(k,sum(0<r['n']-r[key+'nprev']<k for r in t))for k in [16,64,256,1024,4096,16384]])
  print('rankhist',Counter(r['rank']for r in t).most_common(12))
  print('pairs',Counter((r['prior_rank'],r['rank']) for r in t).most_common(8))
  print('gap',Counter(r['gap']for r in t).most_common(8))
 print('seq',' '.join(('' if r['chain'] else '|')+str(r['rank'])+('!'if r['wrong']else '')+('+' if not r['taken'] else '') for r in roi[:100]))
