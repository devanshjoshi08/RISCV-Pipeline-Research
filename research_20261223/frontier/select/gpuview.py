import csv,sys,statistics
for path in sys.argv[1:]or['gpu.csv','qgpu.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B needed active retry% mismatch avgLaunch3 dense/guarded/unguarded/chain us guard× unguard× chain/guard Gguard×')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={i:[]for i in range(4)}
   for r in q:
    if r['kind']==shape and int(r['batch'])==b:g[int(r['mode'])].append(r)
   if min(map(len,g.values()))<16/b:continue
   def avg(i,k='wall'):return statistics.mean(float(r[k])for r in g[i])
   print(shape,b,*[round(x,3)for x in (avg(0,'needed')/b,avg(1,'active')/b,100*avg(1,'retry'),sum(float(r['mismatch'])for i in g for r in g[i]),avg(3,'launches'),*[avg(i)for i in g],avg(0)/avg(1),avg(0)/avg(2),avg(3)/avg(1),avg(0,'gpu')/avg(1,'gpu'))])
