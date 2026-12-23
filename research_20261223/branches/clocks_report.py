from collections import defaultdict,Counter
import csv,sys
def aggregate(paths,verbose=False):
 sums=defaultdict(Counter);per=defaultdict(Counter)
 for path in paths:
    for row in csv.DictReader(open(path)):
       name,model=map(row.pop,['name','model'])
       data=Counter({k:int(v) for k,v in row.items()});sums[model].update(data)
       per[model][name]=data['net']
 if not sums:return
 s=next(iter(sums.values()))
 print('base %d hot %d/%d'%(s['base'],s['hotmiss'],s['hot']))
 for m,s in sums.items():
    print('%10s raw %+6d hc %+6d gated %+5d (%4d/%4d) %d+ %d- %s'%(m,s['raw'],s['hc'],s['net'],s['wins'],s['losses'],sum(x>0 for x in per[m].values()),sum(x<0 for x in per[m].values()),per[m].most_common(3) if verbose else ''))
 return sums,per
if __name__=='__main__':
 for f in sys.argv[1:]:print(f);aggregate([f])
