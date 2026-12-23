from collections import Counter,defaultdict
import csv,sys
def aggregate(paths,detail=False):
 d=defaultdict(Counter);cases=defaultdict(dict)
 for p in paths:
  for row in csv.DictReader(open(p)):
   n,m=map(row.pop,['name','mode'])
   r=Counter({k:int(v) for k,v in row.items()})
   r['net']=r['wins']-r['losses']
   d[m].update(r);cases[n][m]=r
 r=d['mixed']
 print('EAs guessed',r['correct'],'of',r['projected'],'base miss coverage',r['cov_miss'],'additional',r['extra'],'of',r['base'],'reads',r['reads'])
 for m,s in d.items():
    print('%19s %5d/%5d %+6d (%.2f%%) projected EA %d extra-%d from words %d'%(m,s['wins'],s['losses'],s['net'],s['net']*100/max(1,s['base']),s['proj_correct'],s['proj_extra'],s['from_word']))
 if detail:
    order=['direct','upstream','register','both','project','mixed','no_project_value']
    for n,v in cases.items():print(n,v['both']['base'],*[v[k]['net'] for k in order],v['mixed']['net']-v['both']['net'])
 return d,cases
if __name__=='__main__':
 for f in sys.argv[1:]:print(f);aggregate([f],True)
