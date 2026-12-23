import csv,sys,statistics
for fn in sys.argv[1:]or['ceiling.csv','qceiling.csv']:
 a=list(csv.DictReader(open(fn)))
 print(fn,sum(int(r['mismatch'])for r in a),sum(int(r['vsCPU'])for r in a),'mode 4/5/7 blind, 8/9 context cond/joint, 10/11 rich cond/joint, 12 actual, 13/14 context cap32, 15/16 rich cap32')
 for w in (2,4):
  g={}
  for r in a:
   if int(r['width'])==w:g.setdefault(int(r['mode']),[]).append(r)
  if len(g)<12:continue
  avg=lambda i,k:statistics.mean(float(r[k]) for r in g[i])
  print('Width',w,'mode rounds rows launches wall gpu')
  for i in sorted(g):print(i,len(g[i]),*[round(avg(i,k),2)for k in ('rows','launches','wall','gpu')])
  for k in ('wall','gpu'):
   print(k,'blind/jointctx, blind/jointrich, cond/joint ctx+rich, cap32 cond/joint ctx+rich, jointctx/red, jointrich/red',*[round(x,3)for x in [*[min(avg(j,k)for j in (4,5,7))/avg(i,k)for i in (9,11)],*[avg(i,k)/avg(i+1,k)for i in (8,10,13,15)],avg(9,k)/avg(12,k),avg(11,k)/avg(12,k)]])
