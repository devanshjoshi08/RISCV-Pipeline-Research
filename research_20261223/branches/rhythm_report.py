from collections import Counter,defaultdict
import csv,sys
def aggregate(paths):
 d=defaultdict(Counter);cases=defaultdict(dict)
 for p in paths:
  for row in csv.DictReader(open(p)):
   n,m=map(row.pop,['name','model'])
   r=Counter({k:int(v) for k,v in row.items()})
   r['net']=r['wins']-r['losses'];r['raw']=r['raw_good']-r['raw_bad']
   d[m].update(r);cases[n][m]=r
 if not d:return
 print('base,flip,n2,n4,n16,same,hit,near,unseen',*[d['last'][k] for k in ['base','flip','n2','n4','n16','same','hit','near','unseen']])
 for m,s in d.items():
   print('%14s %+5d/%d raw%+7d (%d endpoints, %d transfer)'%(m,s['net'],s['base'],s['raw'],s['endpoint'],s['transfer']))
 z=Counter({n:r['both_change']['net']-r['local']['net'] for n,r in cases.items()})
 print('both_change - local',sum(z.values()),z.most_common(3))
 return d,cases
if __name__=='__main__':
 for f in sys.argv[1:]:print(f);aggregate([f])
