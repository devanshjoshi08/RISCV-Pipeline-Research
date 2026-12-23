import csv,sys,statistics
for path in sys.argv[1:]or['speed.csv','qspeed.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B T emitted active context/padded/serial, context/draft/padding/serial speed vs dense at 1024, tuned dense/draft/pooled us and tuned speed vs dense/draft')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   for t in (0,1):
    g={}
    for r in q:
     if r['kind']==shape and int(r['batch'])==b and int(r['T'])==t:g.setdefault((int(r['chunk']),int(r['mode'])),[]).append(r)
    if not g or len(g.get((1024,0),[]))<16/b:continue
    def avg(i,k='total',ch=1024):return statistics.mean(float(r[k])for r in g[ch,i])
    def best(i):return min((avg(i,ch=z),z) for z,v in g if v==i)
    row=[best(i)for i in (0,3,5)]
    def us(i):return round(row[i][0],1),row[i][1]
    print(shape,b,t,*[round(x,3)for x in [avg(0,'needed')/b,*[avg(v,'active')/b for v in (5,6,7)],*[avg(0)/avg(v) for v in (5,3,6,7)]]],*[us(i)for i in range(3)],round(row[0][0]/row[2][0],3),round(row[1][0]/row[2][0],3))
