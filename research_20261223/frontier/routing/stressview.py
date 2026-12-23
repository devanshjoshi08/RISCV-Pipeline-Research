import csv,statistics
for name in ('sage','olmo'):
 rows=list(csv.DictReader(open(name+'_stress.csv')))
 exact={(r['service'],r['placement'],r['fold'],r['scope'],r['stage'],r['p'],r['quality']):r for r in csv.DictReader(open(name+'_info.csv'))}
 for r in rows:
  if r['quality']==r['real']:
   q=exact[(r['service'],r['placement'],r['fold'],r['scope'],r['stage'],r['p'],r['quality'])]
   assert all(abs(float(r[k])-float(q[k]))<.02 for k in ('fixed','kept','reset','kept1','reset1'))
 for quality in ('0.7','0.85','0.95'):
  for actual in ('0.5','0.7','0.85','0.95'):
   print(name,quality,actual,end=' ')
   for scope in ('all','tail'):
    s=[r for r in rows if r['quality']==quality and r['real']==actual and r['scope']==scope]
    for k in ('fixed','reset'):
     gain=[100*(1-float(r['kept'])/float(r[k]))for r in s]
     print(round(statistics.mean(gain),2),round(min(gain),2),end=' ')
   print()
