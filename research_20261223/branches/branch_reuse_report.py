import collections,csv,sys,pathlib
def read(prefix,label='P'):
 for p in sorted(pathlib.Path('.').glob(f'{prefix}-{label}-*.csv')):
   ds=p.stem.split('-',2)[-1]
   for row in csv.DictReader(open(p)):
      case=row.pop('case')
      yield ds,case,collections.Counter({k:int(v) for k,v in row.items()})
def reuse(label):
 v=list(read('reuse',label));s=sum((r for d,c,r in v),collections.Counter())
 print('reuse',len(v),s['n'],'×28')
 print(' '.join('%s=%.3f%%'%(key,100*s[key]/(28*s['n'])) for key in ['full','negative','ideal','exact','phys','epochs','b8','b2','pass','first']))
def bundles(label):
 v=list(read('bundles',label));keys=sorted(set((r['secondary'],r['limit']) for d,c,r in v))
 print('bundles',len(v)//8)
 print('tag length n base ref fixed either_gain miss_only_gain any_gain vs_ref missing found oldfresh upgrades strong wins loss opp fixes hurt')
 for a,b in keys:
   q=sum((r for d,c,r in v if (r['secondary'],r['limit'])==(a,b)),collections.Counter())
   print(a,b,*[q[k] for k in 'n base ref fixed'.split()],q['fixed']-q['either'],q['fixed']-q['older'],q['fixed']-q['any'],q['fix']-q['hurt'],*[q[k] for k in 'missing found oldfresh upgrade shifts wins loss opp fix hurt'.split()])
if __name__=='__main__':
 for label in sys.argv[1:] or ['P']:reuse(label);bundles(label)
