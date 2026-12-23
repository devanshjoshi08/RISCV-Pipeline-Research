from collections import Counter,defaultdict
import csv,sys
def aggregate(paths,debug=False):
 d=defaultdict(Counter);details=defaultdict(dict);features=[];sources=[]
 for p in paths:
  for row in csv.DictReader(open(p)):
   n,a,c=map(row.pop,['name','source','feature'])
   r=Counter({k:int(v) for k,v in row.items()})
   r['net']=r['wins']-r['losses'];r['ea']=r['ea_wins']-r['ea_losses'];r['fresh']=r['new_good']-r['new_bad']
   r['pos']=r['net']>0;r['neg']=r['net']<0
   if a not in sources:sources.append(a)
   if c not in features:features.append(c)
   d[a,c].update(r);details[a,c][n]=r
 if not d:return
 print('EA correctness / base miss coverage',*features)
 for a in sources:
  r=d[a,'mixed']
  print('%12s %.2f/%.2f'%(a,r['correct']/max(r['offered'],1),r['ea_miss']/max(r['base'],1)),*[d[a,c]['net'] for c in features],'correctEA',r['ea'],'of',r['base'])
  if debug:
   inc={n:s['net']-details[a,'baseline'][n]['net'] for n,s in details[a,'mixed'].items()}
   print(' mixed vs baseline',sum(x>0 for x in inc.values()),sum(x<0 for x in inc.values()),Counter(inc).most_common(5),'fresh',r['fresh']-d[a,'baseline']['fresh'])
 return d,details
if __name__=='__main__':
 for p in sys.argv[1:]:
  print(p);aggregate([p])
