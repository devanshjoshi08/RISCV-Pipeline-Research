import csv,sys,statistics
for path in sys.argv[1:]or['lazy.csv','qlazy.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B emitted launch8/9 headrows8/9 drift8/9 mismatch body× head× replay/lazy replay/lazy sameBody stop/lazy')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   a=[r for r in q if r['kind']==shape and int(r['batch'])==b]
   g=[[r for r in a if int(r['mode'])==i]for i in [8,9]]
   if min(map(len,g))<16/b:continue
   def avg(i,k='total'):return statistics.mean(float(r[k])for r in g[i])
   def ratio(k='total'):return avg(0,k)/avg(1,k)
   body=(avg(0,'body')+avg(1,'body'))/2
   matched=all(i['bodyrows']==j['bodyrows'] and i['passes']==j['passes'] for i,j in zip(*g))
   print(shape,b,*[round(x,4)for x in (avg(0,'tokens')/b,*[avg(i,'passes')for i in range(2)],*[avg(i,'headrows')/b for i in range(2)],*[avg(i,'drift')*16/b for i in range(2)],sum(int(r['mismatch'])for r in a),ratio('body'),ratio('head'),ratio(),(body+avg(0,'head'))/(body+avg(1,'head')+avg(1,'prep')) if matched else -1,(avg(0,'firsttime')/avg(0,'firsttokens'))/(avg(1)/avg(1,'tokens')))])
