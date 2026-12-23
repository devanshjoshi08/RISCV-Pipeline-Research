import csv,sys,statistics
groups=[]
for fn in ['pressure.csv','pressure2.csv']:
 groups.append({r['name'] for r in csv.DictReader(open(fn))})
data={}
cap=10**9
for r in csv.DictReader(open(sys.argv[1])):
 q,p,s,retry=(int(r[i]) for i in ('entries','ports','slots','retry'));cap=min(cap,q)
 data[r['name'],q,p,s,r['mode'],retry]=int(r['cycles'])
print('phase  ports slots    N+8    N+16   N+32   all   order    W8    fresh   post  no_retry')
for h,names in enumerate(groups):
 for p,s in [(2,16),(1,16),(2,8)]:
  a=[]
  for n in sorted(names):
   if (n,cap,p,s,'join',0) not in data:continue
   b=data[n,cap,p,s,'full',0]
   gain=lambda name,extra=0,retry=4:100*(1-data[n,cap+extra,p,s,name,retry]/b)
   v=[gain('full',e,0) for e in (8,16,32)]+[gain(m) for m in ('join','ordered','equal8','fresh','post')]+[gain('join',retry=0)]
   a.append(v)
   if len(sys.argv)>2 and p==2 and s==16:print(f"{n[:18]:18s}",*(f'{x:6.2f}' for x in v))
  if a:print(f'{h+1:3d} {p:6d} {s:5d}',*(f'{statistics.mean(col):6.2f}' for col in zip(*a)))
