import csv,sys,statistics
for name in sys.argv[1:]or['spare.csv','qspare.csv']:
 q=list(csv.DictReader(open(name)))
 print(name,'mismatch',sum(int(r['mismatch'])for r in q),'cpu',sum(int(r['vsCPU'])for r in q))
 print('width batch emit mode order (2,4,5,6,7); rows projection-waves host GPU probe best blind / one-pass wall gpu')
 for width in (2,4):
  for b in (1,4):
   g={i:[]for i in (2,4,5,6,7)}
   for r in q:
    if int(r['width'])==width and int(r['batch'])==b:g[int(r['mode'])].append(r)
   if min(map(len,g.values()))<16/b:continue
   avg=lambda i,k='wall':statistics.mean(float(r[k])for r in g[i])
   print(width,b,round(avg(2,'needed')/b,3),*[tuple(round(avg(i,k)-(k=='launches' and i in (2,6)),2)for i in g) for k in ('rows','launches','wall','gpu','probe')],*[round(min(avg(i,k)for i in (4,5,7))/avg(2,k),3)for k in ('wall','gpu')])
