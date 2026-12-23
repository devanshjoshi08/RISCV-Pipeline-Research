import csv,sys,statistics
for path in sys.argv[1:]or['mpp.csv','qmpp.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B needed active checks mismatches dense/path/chain us at best tile, wall dense/path chain/path gpu dense/path chain/path')
 print('verified',sum(int(r['probed'])for r in q),sum(int(r['checked'])for r in q))
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={}
   for r in q:
    if r['kind']==shape and int(r['batch'])==b:g.setdefault((int(r['mode']),int(r['tile'])),[]).append(r)
   if len(g)<9:continue
   def avg(i,j,k):return statistics.mean(float(r[k])for r in g[i,j])
   def best(i,k='wall'):return min((avg(i,j,k),j)for j in(16,32,64))
   print(shape,b,round(avg(0,16,'needed')/b,3),round(avg(1,16,'active')/b,3),sum(int(r['checked']) for u in g.values()for r in u),sum(int(r['mismatch']) for u in g.values()for r in u),*[(round(best(i)[0],2),best(i)[1])for i in range(3)],*[round(best(i,k)[0]/best(1,k)[0],3)for k in('wall','gpu')for i in(0,2)])
