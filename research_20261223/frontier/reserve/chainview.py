import csv,statistics
s=list(csv.DictReader(open('chains.csv')))
for n in ('smol','qwen'):
 for t in ('1','0.7'):
  for domain in ('text','cpp','json'):
   for k in ('8','24'):
    q=[r for r in s if r['model']==n and r['T']==t and r['domain']==domain and r['k']==k]
    def v(key):return statistics.mean(float(r[key])for r in q)
    def gain(a,b):return round(100*((v(a)+8)/(v(b)+8)-1),2)
    print(n,t,domain,k,*[round(v(key),2)for key in ('fixed','blind','both','gumbel','clair','oracle')],*[gain('both',x)for x in ('blind','gumbel','clair')])
