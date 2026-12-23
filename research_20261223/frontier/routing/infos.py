import csv,statistics
for model in ('sage','olmo'):
 q=list(csv.DictReader(open(model+'_info.csv')))
 print(model,'service,quality, mean+max relative saving vs fixed, vs reset, one-break vs reset, top-decile saving vs fixed, vs reset')
 for service in ('cpu','fused','dma'):
  for quality in ('0.5','0.7','0.85','0.95','1'):
   g=[r for r in q if r['service']==service and r['quality']==quality and r['placement']in ('qtr','half') and int(r['stage'])!=0]
   def f(a,b,t='all'):
    z=[100-100*float(r[a])/float(r[b])for r in g if r['scope']==t]
    return round(statistics.mean(z),2),round(max(z),2)
   print(service,quality,f('kept','fixed'),f('kept','reset'),f('kept1','reset'),f('kept','fixed','tail'),f('kept','reset','tail'))
