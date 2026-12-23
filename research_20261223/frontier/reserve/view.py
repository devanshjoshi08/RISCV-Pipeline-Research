import csv,statistics
rows=list(csv.DictReader(open('rank.csv')))
print('model,temp,draft,domain,accept, K8 additional successes, gains vs blind / own gumbel / clairvoyance, gap vs oracle')
for name in ('smol','qwen'):
 for t in ('1','0.7'):
  for source in ('lookup','early','late'):
   for domain in ('text','cpp','json'):
    s=[r for r in rows if r['model']==name and r['T']==t and r['source']==source and r['domain']==domain and r['k']=='8']
    def val(k):return statistics.mean(float(r[k])for r in s)
    def pct(a,b):return round(100*(val(a)+16)/(val(b)+16)-100,2)
    print(name,t,source,domain,*[round(val(k),2)for k in ('a','random','blind','noise','both','gumbel','clair','clairnoise')],*[pct('both',k)for k in ('blind','gumbel','clair')],pct('clairnoise','both'))
