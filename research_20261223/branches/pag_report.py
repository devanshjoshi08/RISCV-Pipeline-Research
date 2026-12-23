import csv,sys,collections
from collections import Counter,defaultdict
def byfile(path):
 d=defaultdict(dict)
 for row in csv.DictReader(open(path)):
  name,model,pol=map(row.pop,['name','model','policy'])
  d[model,pol][name]=Counter({k:int(v) for k,v in row.items()})
 return d
def aggregate(paths,n=6):
 d=defaultdict(Counter)
 for path in paths:
  for key,cases in byfile(path).items():
   for case,v in cases.items():
    v['net']=v['wins']-v['losses']
    v['tile']=v['tile_wins']-v['tile_losses']
    d[key].update(v)
 if not d:return
 x=next(iter(d.values()))
 print('miss=%d C1=%+d/%+d=%+d'%(x['misses'],x['tile_wins'],x['tile_losses'],x['tile']))
 for key,v in sorted(d.items(),key=lambda p:-p[1]['net'])[:n]:
  print('%10s p%s %+d (%+d/%+d) common %d, C1 unique %d, PAg unique %d, %d reads %d writes'%(key[0],key[1],v['net'],v['wins'],v['losses'],v['both'],v['tile_wins']-v['both'],v['wins']-v['both'],v['reads'],v['writes']))
 return d
if __name__=='__main__':
 for f in sys.argv[1:]:
  print(f);aggregate([f])
