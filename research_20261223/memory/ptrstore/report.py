import csv,sys
from collections import Counter
for name in sys.argv[1:]:
 print(name,'\ndepth trace demand ld st new near xfer fit unseen')
 for dep in (1,2):
  t=Counter()
  for r in csv.DictReader(open(name)):
   if int(r['depth'])!=dep:continue
   cols=('demand','load','store','alone','near','index','fit','nsnew')
   t.update({k:int(v)for k,v in r.items() if k!='trace'})
   print(dep,r['trace'].split('.')[1],*(r[k] for k in cols))
  print('ALL',*(t[k]for k in cols))
