"""Distribution of paired deltas, with nominal reference as an explicit separate result."""
from event_report import *
from pathlib import Path
here=Path(__file__).resolve().parent
def load():
 votes={r['trace']:r for r in csv.DictReader((here.parent/'stability/pilot_votes.csv').open()) if r['rng']=='0'}
 streams=defaultdict(dict)
 for ds in ('cbp0_0','spec26','server','gtrace_v2'):
  for lab in ('vary','trial' if ds=='cbp0_0' else 'keyed'):
   path=here/f'event-{lab}-{ds}.csv'
   names=set()
   for row in csv.DictReader(path.open()):
    if ds=='cbp0_0' and row['name'].split('_')[0] not in ('compress','int','web'):continue
    n=row['name'] if ds=='cbp0_0' else ds+'_'+row['name']
    names.add(n)
    seed=int(row['seed']);m=row['mode']
    gen='official' if seed==-1 else ('native' if lab=='vary' else 'keyed')
    k=n,seed,m
    if gen=='native':
      r=votes[n]
      assert row['total']==r['n'] and row['refmiss']==r[f'seed{seed}'],(n,seed,row,r)
    assert k not in streams[gen]
    streams[gen][k]=row
   assert len(names)==(3 if ds=='cbp0_0' else 1)
 names=sorted({n for n,s,m in streams['official']})
 assert len(names)==6
 for (n,s,m),r in streams['official'].items():
    z=streams['native'][n,0,m]
    for k in r:
       if k!='seed':assert r[k]==z[k],(n,m,k,r[k],z[k])
 return streams,names
def report():
 streams,names=load()
 with (here/'event_compare.csv').open('w') as out:
   keys='generator,trace,mode,seeds,base,base_sd,mean,paired_sd,min,max,unpaired_sd,mean_drift,mean_direct,residual'
   print(keys,file=out)
   for gen,rows in streams.items():
    seeds=[-1] if gen=='official' else list(range(5))
    for case in names+['CBP','x86','all']:
      keep=[n for n in names if case==n or case=='all' or case=='CBP' and n.endswith('_0_0') or case=='x86' and not n.endswith('_0_0')]
      for m in ('loop','run','looprun','shift'):
        def get(field):return [sum(int(rows[n,s,m][field]) for n in keep) for s in seeds]
        def minus(x,y):return [a-b for a,b in zip(x,y)]
        base=get('refmiss'); shadow=get('shadow'); actual=get('miss')
        measure=actual if m!='shift' else shadow
        std=st.stdev if len(seeds)>1 else lambda x:None
        gap=minus(base,measure)
        indep=math.hypot(std(base),std(measure)) if len(seeds)>1 else None
        data=[gen,case,m,len(seeds),st.mean(base),std(base),st.mean(gap),std(gap),min(gap),max(gap),indep,st.mean(get('drift')),st.mean(minus(shadow,actual)),st.mean(minus(base,shadow))]
        print(*('' if x is None else round(x,4) if isinstance(x,float) else x for x in data),sep=',',file=out)
 print('Verified nominal trajectories against native initial seed 0 and native five-seed baselines against independent pilot_votes.')
if __name__=='__main__':report()
