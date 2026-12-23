import csv
rows=list(csv.DictReader(open('unif.csv')))
print('model exit scope marg, n acc, expected unit cost above 1, gain% both over fixed, base, noise, clair, remaining%')
for name in ('smol','qwen'):
 for exit in ('early','late'):
  for scope in ('all','visited'):
   for marg in ('*','0.25','0.5','0.75'):
    s=[r for r in rows if r['model']==name and r['exit']==exit and r['scope']==scope and (marg=='*'or r['marg']==marg)]
    def total(k):return sum(float(r[k])for r in s)
    n=total('n')
    def pct(a,b):return round(100-100*(total(a)+n)/(total(b)+n),2)
    print(name,exit,scope,marg,int(n/7 if marg=='*'else n),round(total('accepted')/n,2),round(total('both')/n,3),*[pct('both',k)for k in ('fixed','base','noise','clair')],pct('oracle','both'))
