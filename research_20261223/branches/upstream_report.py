import csv,gzip,sys
from collections import Counter,defaultdict
def summarize(path):
 per=defaultdict(Counter);detail={}
 totals=Counter()
 for r in csv.DictReader(gzip.open(path,'rt')):
    n,p=map(r.pop,['name','pc'])
    t=Counter({k:int(v) for k,v in r.items()})
    per[n].update(t);totals.update(t);detail[n,p]=t
 keys='miss old child extra relation extra_old inflight_only from_ea from_value from_left from_right'.split()
 print(path,*keys)
 for n,s in [*per.items(),('TOTAL',totals)]:print(n,*map(s.get,keys))
 print('Top sites by extra_old')
 for (n,p),s in sorted(detail.items(),key=lambda x:-x[1]['extra_old'])[:10]:print(n,p,*map(s.get,keys))
 return totals,detail
if __name__=='__main__':
 for p in sys.argv[1:]:summarize(p)
