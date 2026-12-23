import csv
rows=list(csv.DictReader(open('calibration.csv')))
print('model scope kind, stage, positions, accepted%, base accuracy, stage accuracy, option gains vs base + reset, all decided upfront vs base, same for marginal c=.5')
for name in ('smol','qwen'):
 for scope in ('all','visited'):
  for kind in ('full','sparse'):
   for d in ('1','2','3','4'):
    s=[r for r in rows if r['model']==name and r['scope']==scope and r['kind']==kind and r['stage']==d]
    def total(k,c=False):return sum(float(r[k])for r in s if not c or r['marg']=='0.5')
    def cap(k):return 100*total(k)/total('n')
    def diff(x,k,c):return round(100-100*total(x,c)/total(k,c),2)
    print(name,scope,kind,d,int(total('n')/5),*[round(cap(k),1)for k in ('positive','early','late')],*[diff(a,b,c)for c in (False,True)for a,b in [('option','before'),('option','reset'),('upfront','before')]])
