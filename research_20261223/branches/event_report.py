"""Paired per-case common variates vs nominal control. Pool seeds only within a generator."""
import argparse,csv,statistics as st,math
from collections import defaultdict,Counter
def read(paths):
 rows={}
 for path in paths:
  for row in csv.DictReader(open(path)):
   key=(row.pop('name'),int(row.pop('seed')),row.pop('mode'))
   d=Counter({k:int(v) for k,v in row.items() if k not in ('digest','checksum')})
   d['net']=d['refmiss']-d['miss'];d['resid']=d['refmiss']-d['shadow'];d['direct']=d['shadow']-d['miss'];d['fixed']=d['refmiss']-d['passive']
   assert d['wins']-d['losses']==d['direct']
   assert d['net']==d['resid']+d['direct']
   assert key not in rows
   rows[key]=d
 return rows
def sample(rows,case=None):
 sums=defaultdict(Counter)
 for (name,seed,m),r in rows.items():
  if case is not None and name!=case:continue
  sums[seed,m].update(r);sums[seed,m]['count']+=1
 return sums
def describe(sums):
 seeds=sorted({s for s,_ in sums if s>=0})
 official=any(s<0 for s,_ in sums)
 modes=sorted({m for _,m in sums})
 def get(s,m,k):return sums[s,m][k]
 assert len({r['count'] for r in sums.values()})==1
 def pair(m,k):
  nom=get(-1,m,k) if official else None
  a=[get(s,m,k) for s in seeds]
  return nom,a
 def report(m,k,relative='base'):
  nom0=official and get(-1,relative,'miss')
  nom,x=pair(m,k)
  if official:nom=nom0-nom
  _,base=pair(relative,'miss')
  d=[a-b for a,b in zip(base,x)]
  if not d:return str(nom)
  std=st.stdev if len(d)>1 else lambda x:float('nan')
  return '%s; %+.1f sd%.1f [%+d,%+d] unpaired_sd%.1f'%('na' if nom is None else '%+d'%nom,st.mean(d),std(d),min(d),max(d),math.hypot(std(x),std(base)))
 def value(m,k):
  a,b=pair(m,k)
  return ('%d'%a if a is not None else 'na')+('/%.1f'%st.mean(b) if b else '')
 print('cases=%d seeds=%d nominal/keyed base=%s total=%s stale=%s spurious=%s missed=%s active=%s fixed=%s'%(
  next(iter(sums.values()))['count'],len(seeds),*(value('base',x) for x in ['miss','total','stale','spurious','missed','looplive','fixed'])))
 for m in modes:
  if m=='base':continue
  print('%-8s %-58s drift=%-15s direct=%-14s resid=%s'%(m,report(m,'shadow' if m=='shift' else 'miss'),value(m,'drift'),value(m,'direct'),value(m,'resid')))
 if 'looprun' in modes and 'run' in modes:print('guard+   '+report('looprun','miss','run'))
def main():
 p=argparse.ArgumentParser();p.add_argument('files',nargs='+');p.add_argument('-v',action='store_true')
 a=p.parse_args();rows=read(a.files)
 if a.v:
   for name in sorted({n for n,s,m in rows}):print(name);describe(sample(rows,name))
 describe(sample(rows))
if __name__=='__main__':main()
