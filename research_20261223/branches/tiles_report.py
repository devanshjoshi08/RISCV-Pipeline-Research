import csv,sys,collections
from collections import Counter,defaultdict
def byfile(path):
 series=defaultdict(dict)
 for row in csv.DictReader(open(path)):
  name,mode,closed=map(row.pop,['name','mode','closed'])
  series[name][mode,int(closed)]=Counter({k:int(v) for k,v in row.items()})
 return series
def aggregate(paths,detail=False):
 series={}
 for path in paths:
  for name,stats in byfile(path).items():series[path,name]=stats
 results={};totals=Counter()
 for (p,n),stats in series.items():
  if ('cross',0) not in stats:continue
  x=stats['cross',0]
  t=Counter(x);t['net']=x['wins']-x['losses']
  for mode in ['any','same','global']:
   if (mode,0) in stats:
    t[mode]=stats[mode,0]['wins']-stats[mode,0]['losses']
  if ('cross',1) in stats:
   y=stats['cross',1];t['closed']=x['misses']-y['misses']+y['wins']-y['losses']
  t['pos']=t['net']>0;t['neg']=t['net']<0
  t['cpos']=t['closed']>0;t['cneg']=t['closed']<0
  t['roi']=x['count']-x['start']
  results[p,n]=t;totals.update(t)
 def show(name,t):
  miss=max(1,t['misses']);roi=max(1,t['roi'])
  print('%s N %d B %d misses %d net %+d (%+.2f%%, %+.4f MPKI, +%d/-%d), flush %+d (%+.2f%%, +%d/-%d), same %+d any %+d glob %+d repeat %d cond_self %d R/W %.2f/%.2f per KI'%(name,t['roi'],t['branches'],t['misses'],t['net'],100*t['net']/miss,1000*t['net']/roi,t['pos'],t['neg'],t['closed'],100*t['closed']/miss,t['cpos'],t['cneg'],t['same'],t['any'],t['global'],t['repeat_ip'],t['all_cond_self'],1000*t['accesses']/roi,1000*t['writes']/roi))
 if detail:
  for (p,n),t in results.items():show(n,t)
 show('ALL %d'%len(results),totals)
 return totals,results
if __name__=='__main__':
 for f in sys.argv[1:]:
  print(f);aggregate([f])
