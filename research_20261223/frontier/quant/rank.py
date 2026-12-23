"""Check the phase ranks and identify the n=192 shared-pair graph directly from frozen taps."""
import csv,collections
m=[sum(1<<int(s)for s in r[2:])for r in list(csv.reader(open('wire.csv')))[1:]]
def rank(v):
 a={}
 for x in v:
  while x:
   q=x.bit_length()-1
   if q in a:x^=a[q]
   else:a[q]=x;break
 return len(a)
def rol(x,g):
 z=x>>32
 return ((z<<g)&((1<<480)-1))|(z>>(480-g))
edges=collections.defaultdict(list);pairs=[]
for i,x in enumerate(m):
 for j,y in enumerate(m[:i]):
  if (x&y).bit_count()==2:
   pairs.append(x&y)
   edges[i].append(j);edges[j].append(i)
assert len(set(pairs))==len(m)==192 and len(edges)==192 and all(len(v)==2 for v in edges.values())
reached={0};todo=[0]
while todo:
 for w in edges[todo.pop()]:
  if w not in reached:reached.add(w);todo.append(w)
assert len(reached)==192 and rank(m)==191 and rank(pairs)==192
print('shared pairs, rank, output rank',len(pairs),rank(pairs),rank(m))
print('combined ranks',*[rank([rol(x,h*30)for x in m for h in range(g)])for g in range(1,17)])
