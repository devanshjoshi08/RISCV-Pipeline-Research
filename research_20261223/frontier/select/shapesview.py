import csv,sys,statistics
from pathlib import Path
for name in sys.argv[1:]or['target','qtarget']:
 q=sum([list(csv.DictReader(open(str(p))))for p in sorted(Path('.').glob(name+'[0-9]*.csv'))],[])
 if not q:continue
 print(name,'rel min max',min(float(r['relative'])for r in q),max(float(r['relative'])for r in q),'mismatch',sum(int(r['mismatch'])for r in q))
 print('shape B emitted first avg-waves dense/path/chain/first us/tok tuned; wall dense/path chain/path stop/path; gpu dense/path chain/path')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={}
   for r in q:
    if r['kind']==shape and int(r['batch'])==b:g.setdefault((int(r['mode']),int(r['tile'])),[]).append(r)
   tiles=sorted(set(j for i,j in g))
   def avg(i,j,k):return statistics.mean(float(r[k])for r in g[i,j])
   def speed(i,j,k):return avg(i,j,k)/avg(i,j,'first'if k=='firstTime'else'needed')
   def best(i,k='wall'):return min((speed(i,j,k),j)for j in tiles)
   first=best(2,'firstTime')
   print(shape,b,*[round(avg(i,tiles[0],k)/d,3) for i,k,d in [(0,'needed',b),(2,'first',b),(2,'launches',1)]],*[(round(best(i)[0],1),best(i)[1])for i in range(3)],(round(first[0],1),first[1]),*[round(v,3) for v in (best(0)[0]/best(1)[0],best(2)[0]/best(1)[0],first[0]/best(1)[0],best(0,'gpu')[0]/best(1,'gpu')[0],best(2,'gpu')[0]/best(1,'gpu')[0])])
