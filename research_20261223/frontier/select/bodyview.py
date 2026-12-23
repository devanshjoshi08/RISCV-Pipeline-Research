"""Paired target verifier screen. B4 has only two independent prompt groups."""
import csv,sys,statistics
for path in sys.argv[1:]or['body.csv','qbody.csv']:
 q=list(csv.DictReader(open(path)))
 print(path,'shape B pairs emit active drift head× target× fixedBody× body× median× pairWin% first× second×')
 for shape in ('latebeam','latebinary'):
  for b in (1,4):
   g={}
   for r in q:
    if r['kind']!=shape or int(r['batch'])!=b:continue
    g.setdefault((r['request'],r['rep']),{})[int(r['mode'])]=r
   p=[(u[0],u[5])for u in g.values()if len(u)==2]
   if not p:continue
   def mean(i,k):return statistics.mean(float(t[i][k])for t in p)
   def ratio(k):return mean(0,k)/mean(1,k)
   def gt(a,k='total'):return float(a[0][k])/float(a[1][k])
   body=(mean(0,'body')+mean(1,'body'))/2
   def byfirst(j):
    rows=[u for u in g.values() if len(u)==2 and list(u)[0]==j]
    if not rows:return float('nan')
    return sum(float(u[0]['total']) for u in rows)/sum(float(u[5]['total'])for u in rows)
   print(shape,b,len(p),*[round(x,4)for x in (mean(1,'needed')/b,mean(1,'active')/b,mean(0,'drift'),ratio('head'),ratio('total'),(body+mean(0,'head'))/(body+mean(1,'head')),ratio('body'),statistics.median(map(gt,p)),100*sum(gt(t)>1 for t in p)/len(p),byfirst(5),byfirst(0))])
