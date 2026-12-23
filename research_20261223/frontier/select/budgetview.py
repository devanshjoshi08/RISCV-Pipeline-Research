import csv,sys,statistics
for path in sys.argv[1:]or['budget.csv','qbudget.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'mismatch',sum(int(r['mismatch'])for r in q))
 print('kind B budget emitted max active dense µs/t, tile screen µs/t, tile ratio cpu/gpu')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={}
   for r in q:
    if r['kind']==shape and int(r['batch'])==b:g.setdefault((int(r['budget']),int(r['mode']),int(r['tile'])),[]).append(r)
   if not g:continue
   rates={}
   for w in sorted(set(k[0] for k in g)):
    if not all((w,i,j) in g for i in [0,1]for j in [16,32,64]):continue
    def avg(i,j,k):return statistics.mean(float(r[k])for r in g[w,i,j])
    def best(i,k='wall'):return min((avg(i,j,k)/avg(i,j,'needed'),j)for j in [16,32,64])
    print(shape,b,w,*[round(avg(1,16,k)/b,3)for k in ('needed','maximum','active')],*[(round(best(i)[0],1),best(i)[1])for i in range(2)],*[round(best(0,k)[0]/best(1,k)[0],3) for k in ('wall','gpu')])
    for i in [0,1]:
      for k in ('wall','gpu'):rates.setdefault((i,k),[]).append((best(i,k)[0],w))
   if rates:print('best',*[(round(min(rates[i,'wall'])[0],1),min(rates[i,'wall'])[1])for i in range(2)],*[round(min(rates[0,k])[0]/min(rates[1,k])[0],3)for k in ('wall','gpu')])
