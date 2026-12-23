import csv,sys,statistics
for path in sys.argv[1:]or['chase.csv','qchase.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B emitted first rows passes drift disagree dense/context chain+retry/context chain-stop/context dense-us/tok context-us/tok chain-us/tok stop-us/tok')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={i:[]for i in (0,5,8)}
   for r in q:
    if r['kind']==shape and int(r['batch'])==b:g[int(r['mode'])].append(r)
   if min(map(len,g.values()))<16/b:continue
   def total(i,k):return sum(float(r[k])for r in g[i])
   def avg(i,k):return total(i,k)/len(g[i])
   def ut(i):return total(i,'total')/total(i,'needed')
   one=total(8,'firsttime')/total(8,'firsttokens')
   print(shape,b,*[round(v,4)for v in (avg(5,'needed')/b,avg(8,'firsttokens')/b,avg(8,'active')/b,avg(8,'passes'),total(8,'drift'),sum(total(i,'mismatch') for i in g),ut(0)/ut(5),ut(8)/ut(5),one/ut(5),ut(0),ut(5),ut(8),one)])
