import csv
from collections import Counter
for suffix,trace in [('S','64'),('F','fp')]:
 total=Counter(); checked=0
 def key(r):return tuple(int(r[x])for x in ('ef','query'))
 ref={}
 for row in csv.DictReader(open('data/ann.traffic'+trace+'.csv')):
  if row['reuse']!='0' or (row['mode'],row['width']) not in [('1','1'),('2','8')]:continue
  ref[key(row)+(int(row['mode']=='1'),)]=row
 for row in csv.DictReader(open('data/ann.packed'+suffix+'.csv')):
  mode=int(row['mode']);r=ref[key(row)+(mode,)]
  for actual,expected in [('heads','rows'),('refined','refine'),('waves','batches'),('pops','pops'),('peak','peak')]:
   assert row[actual]==r[expected],(actual,expected,row,r)
  if not mode:
    total.update({k:int(row[k])for k in ('score','library','pops','heads','refined')})
  checked+=1
 print(suffix,checked,'rows',total)
