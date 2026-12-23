import csv,statistics,sys
for path in sys.argv[1:]or ['paths.csv','qpaths.csv']:
 d=list(csv.DictReader(open(path)));print(path,'shape B T emitted, active edge/pool/top/extra128, speed edge/pool/top/extra128 vs dense, top-passes, pool vs top')
 for kind in ('binary','beam','latebinary','latebeam'):
  for b in ('1','4'):
   for temp in ('0','1'):
    a=[r for r in d if r['kind']==kind and r['batch']==b and r['T']==temp]
    if not a:continue
    def avg(mode,k):
      return statistics.mean(float(r[k])for r in a if r['mode']==str(mode))
    tt=[avg(i,'total')for i in range(5)]
    print(kind,b,temp,round(avg(0,'needed')/int(b),3),*[round(avg(i,'active')/int(b),2)for i in range(1,5)],*[round(tt[0]/v,3)for v in tt[1:]],round(avg(3,'passes'),3),round(tt[3]/tt[2],3))
