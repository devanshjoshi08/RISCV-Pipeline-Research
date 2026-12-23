import csv
s=list(csv.DictReader(open('throughput.csv')))
print('model,domain,spares,waves,tokens per req-wave fixed/blind/noise/both/gumbel/oracle, both gains vs blind/Gumbel, oracle residual')
for model in ('smol','qwen'):
 for domain in ('text','cpp','json'):
  for k in ('4','8','16','24'):
   vals=[]
   for w in ('12',):
    q=[r for r in s if r['model']==model and r['domain']==domain and r['k']==k and r['waves']==w]
    def v(key):
     g=[r for r in q if r['mode']==key]
     return sum(int(r['tokens'])for r in g)/(len(g)*16*int(w))
    def g(a,b):return round(100*(v(a)/v(b)-1),2)
    print(model,domain,k,w,*[round(v(key),4)for key in ('fixed','blind','noise','both','gumbel','oracle')],g('both','blind'),g('both','gumbel'),g('oracle','both'))
