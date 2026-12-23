import csv
for f in ('sage','olmo'):
 z=list(csv.DictReader(open(f+'_retention.csv')))
 for g in (0,2):
  print(f,'setup',g,'capacity budget best decay, score, prior%, rank%, dual%, novelty%, best ratio next Oracle gap%, nearest Oracle gap%, transfers')
  for c in sorted({int(r['capacity'])for r in z}):
   for b in (1,2,8):
    s={}
    for r in z:
     if int(r['capacity'])==c and int(r['budget'])==b:
      a=s.setdefault(r['rule'],[0,0,0]);a[0]+=int(r['miss'])+g*int(r['setup']);a[1]+=int(r['rows']);a[2]+=int(r['copies'])
    def value(k):x,n,_=s[k];return x/n
    def win(keys):return min((value(k),k)for k in s if k.startswith(keys))
    x,k=win(('d1','d2','d4','d8','d3'))
    print(c,b,k,round(x,4),*[round((x-win(v)[0])*100/x,2)for v in ('p',('r','q'),'dual','novel','next','nearest')],round(s[k][2]/s[k][1],3))
