import csv,sys,statistics
for path in sys.argv[1:]or['reject.csv','qreject.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'mismatch',sum(int(r['mismatch'])for r in q),'CPU',sum(int(r['vsCPU'])for r in q))
 print('width B emitted, active, physical, launches, wall, GPU, speed vs dense / standard chain / feasible chain, GPU-vs-ordinary, active overflow>32')
 for w in (2,4):
  for b in (1,4):
   g={i:[]for i in range(max(int(r['mode'])for r in q)+1)}
   for r in q:
    if int(r['width'])==w and int(r['batch'])==b:g[int(r['mode'])].append(r)
   if min(map(len,g.values()))<16/b:continue
   avg=lambda i,k='wall':statistics.mean(float(r[k])for r in g[i])
   print(w,b,round(avg(0,'needed')/b,2),*[tuple(round(avg(i,k)/z,2)for i in g) for k,z in [('active',b),('rows',1),('launches',1),('wall',1),('gpu',1)]],*[round(avg(i)/avg(2),3)for i in (0,1,3)],round(avg(1,'gpu')/avg(2,'gpu'),3),sum(float(r['active'])>32 for r in g[2]))
