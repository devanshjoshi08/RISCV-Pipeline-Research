import csv,math,statistics
for name in ('smol','qwen'):
 for tag in ('conf','late'):
  rows=list(csv.DictReader(open('../routing/'+name+'_'+tag+'.csv')))
  x=[float(r['p'])/float(r['q']) for r in rows]
  print(name,tag,'conditional single rate',statistics.mean(min(v,1)for v in x))
  for b in (2,4,8,16):
   base=joint=0
   for j in range(31):
    for start in range(0,16,b):
     v=[x[((u%8)*2+(u//8))*31+j]for u in range(start,start+b)]
     base+=math.prod(min(1,v0)for v0 in v)
     joint+=min(1,math.prod(v))
   print('B',b,'independent, joint',*[round(k*b/(31*16),4)for k in (base,joint)])
