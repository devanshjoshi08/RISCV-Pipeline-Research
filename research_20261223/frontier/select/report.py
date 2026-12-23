import csv,statistics,itertools,sys
for f in sys.argv[1:] or ['batch.csv']:
 d=list(csv.DictReader(open(f)))
 for t in ('0','1'):
  print(f,t,'tile1 x1/x4/x16  tile16 x1/x4/x16  average tail/exact queues x1')
  for arm in dict.fromkeys(r['scheme']for r in d):
   q=[r for r in d if r['scheme']==arm and r['T']==t]
   def avg(k,b='1',z='1'):
    a=[float(r[k])for r in q if r['batch']==b and r['tile']==z]
    return round(statistics.mean(a),4)if a else 0
   print(arm,*[avg('bpw',str(b),str(z))for z in (1,16) for b in (1,4,16)],avg('nextra'),avg('nexact'))
