import csv
rows=list(csv.DictReader(open('batches.csv')))
print('model exit subset K n acc, total emitted/req random q entropy uniform blind full clairvoyant oracle, full % gains blind/clair, oracle room %')
for name in ('smol','qwen'):
 for exit in ('early','late'):
  for scope in ('all','first','root'):
   for k in ('1','2','3'):
    s=[r for r in rows if r['model']==name and r['exit']==exit and r['scope']==scope and r['k']==k]
    def total(k):return sum(float(r[k])for r in s)
    n=total('n')
    def pct(a,b):return round(100*(total(a)+n)/(total(b)+n)-100,2)
    print(name,exit,scope,k,int(n),round(total('accepted')/n,2),round(1+total('accepted')*int(k)/4/n,3),*[round(1+total(a)/n,3)for a in ('q','entropy','noise','base','both','clair','oracle')],pct('both','base'),pct('both','clair'),pct('oracle','both'))
