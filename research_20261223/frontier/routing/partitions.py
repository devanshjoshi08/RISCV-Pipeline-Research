import csv,statistics
for n in ('sage','olmo'):
 rows=list(csv.DictReader(open(n+'_partition.csv')))
 print(n,'(mean, best) dynamic vs train-static, dyn vs oracle, oracle vs oracle, dynamic best placement vs best static (50% cap)')
 for service in sorted({r['service']for r in rows}):
  g=[r for r in rows if r['service']==service]
  for group in [('qtr','half'),('qtrhead','head','tail')]:
   q=[r for r in g if r['placement']in group]
   def stats(x):return tuple(round(y,2)for y in (statistics.mean(x),max(x)))
   def dif(a,b):return stats([100-100*float(r[a])/float(r[b])for r in q])
   print(service,group[0],dif('dynamic_train','static_train'),dif('dynamic_train','static_oracle'),dif('dynamic_oracle','static_oracle'))
  gains=[]
  for p in sorted({r['p']for r in g}):
    h=[r for r in g if r['placement']in ('half','head','tail')and r['p']==p]
    def best(k):return min(float(v[k])for v in h)
    gains.append(100-100*best('dynamic_train')/best('static_train'))
  print(service,'best',stats(gains))
