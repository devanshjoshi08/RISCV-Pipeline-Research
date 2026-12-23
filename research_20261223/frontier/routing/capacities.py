import csv
for name in ('sage','olmo'):
 d=list(csv.DictReader(open(name+'.csv')))
 for c in (0,2,6,20):
  print(name,c,'capacity, visits, best fixed, train, train %+ vs best fixed, oracle fixed, oracle-fit')
  for cap in sorted({int(r['capacity'])for r in d}):
   p=[r for r in d if int(r['capacity'])==cap and int(r['setup'])==c]
   def tot(k):return sum(int(r[k])for r in t)
   def opt(form,oracle=False):
    z=[]
    for mode in ('oracle',)if oracle else ('lru','decay','lfu','mixed'):
     a=[r for r in p if r['mode']==mode and r['placement']==form]
     n=sum(int(r['rows'])for r in a)
     x=sum(int(r['miss'])+c*int(r['used'])for r in a)/n
     z.append((x,mode,round(1-sum(int(r['used'])for r in a)/n,3)))
    return min(z)
   a=opt('fixed');b=opt('fit')
   print(cap,a[1],round(a[0],3),a[2],b[1],round(b[0],3),b[2],round((1-b[0]/a[0])*100,2),round(opt('fixed',True)[0],3),round(opt('fit',True)[0],3))
