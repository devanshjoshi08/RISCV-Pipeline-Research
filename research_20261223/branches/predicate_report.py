import csv,sys
from collections import Counter,defaultdict
def aggregate(paths):
 d=defaultdict(Counter)
 details=defaultdict(Counter)
 for p in paths:
  for row in csv.DictReader(open(p)):
   n,g,m=map(row.pop,['name','group','mode'])
   r=Counter({k:int(v) for k,v in row.items()})
   r['net']=r['wins']-r['losses']
   r['raw']=r['raw_good']-r['raw_bad']
   r['pos']=r['net']>0;r['neg']=r['net']<0
   d[g,m].update(r);details[g,m][n]=r['net']
 if not d:return
 t=d['all','pc']
 print('all %d/%d covered %d/%d prior %d/%d via stores %d'%(t['base'],t['total'],t['cov_miss'],t['covered'],t['eq'],t['old'],t['store']))
 for (g,m),s in d.items():
   if g!='all':continue
   print('%14s %d+%d- raw %+7d %6d/%-5d net %+6d (early %+5d, newEA %+5d) top %s'%(m,s['pos'],s['neg'],s['raw'],s['wins'],s['losses'],s['net'],d['early',m]['net'],d['new_pc_ea',m]['net'],details[g,m].most_common(2)))
 return d,details
if __name__=='__main__':
 for f in sys.argv[1:]:
  print(f);aggregate([f])
