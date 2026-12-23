import sys,csv,statistics
from collections import defaultdict
m=statistics.median
for path in sys.argv[1:]:
 d=defaultdict(lambda:defaultdict(dict));sig={};slow=total=0
 for row in csv.DictReader(open(path)):
  k=tuple(int(row[x]) for x in ('n','size','w'))
  i=int(row['trial']);q=int(row['mode'])
  assert sig.setdefault((k,i),row['check'])==row['check']
  d[k][i][q]=int(row['cpu'])/int(row['steps'])
  slow+=int(row['wall'])>int(row['cpu'])*1.1;total+=int(row['wall'])
 print(path,'seconds',round(total*1e-9,2),'slow',slow)
 print('n B W | auto pair two hint sham nop | pair/two pair/hint sham/hint auto/hint auto/two')
 for k,seq in d.items():
  a=list(seq.values())
  pairs=[(1,2),(1,3),(4,3),(0,3),(0,2)]
  def ratio(x,y):
   r=[q[x]/q[y]for q in a]
   return f'{m(r):.3f}({sum(t>1 for t in r)}/{len(r)})'
  print(*k,'|',*(f'{m(v[i]for v in a):.2f}'for i in range(6)),'|',*(ratio(*p)for p in pairs))
