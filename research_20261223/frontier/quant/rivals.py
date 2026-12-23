import csv,statistics,sys
for f in sys.argv[1:] or ('rival_bf16.csv','rival_held.csv'):
 d=list(csv.DictReader(open(f)))
 print(f,'armed gates depth groups terminals linearFanout fit bpw raw')
 for a in dict.fromkeys(r['arm']for r in d):
  g=[r for r in d if r['arm']==a]
  print(a,*[g[0][k]for k in ['gates','depth','groups','sources','maxfan']],*[round(statistics.mean(float(r[k])for r in g),5)for k in ('solve','bpw')],sum(int(r['raw'])for r in g))
