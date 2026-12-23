from hidden_summary import *
def read(label):
 rows={}
 previous=get('B')
 for p in pathlib.Path('.').glob(f'recovery-{label}-*.csv'):
    ds=p.stem.split('-',2)[-1]
    for r in csv.DictReader(open(p)):
       key=ds,r.pop('case'),1
       m=r.pop('mode');q={k:int(v) for k,v in r.items()}
       assert q['miss']==q['ntmiss']+q['tkmiss']
       if q['replays']:
          assert q['replays']==q['target'] and q['attempt']==q['busy']+q['install']
       if label=='T' and m in previous[key]:
          z=previous[key][m]
          for k in ['n','hits','miss','target','ntmiss','tkmiss']:assert q[k]==z[k]
       rows.setdefault(key,{})[m]=q
 for k,w in rows.items():
    for f in ('n','hits','target'):assert len(set(v[f] for v in w.values()))==1,k
 return rows
def report(label):
 x=read(label)
 print(label,len(x))
 for ds in ['all',*sorted({k[0] for k in x})]:
    q=[w for k,w in x.items() if ds=='all' or ds==k[0]]
    if not q:continue
    print(ds,len(q),'errors vs_hits + - vs_full retained% tagged_errors hitwrites misswrites install banks target')
    for m in q[0]:
       if not all(m in w for w in q):continue
       def total(m,f='miss'):return sum(w[m][f] for w in q)
       a,b,c=total('tv_only'),total('assert_low'),total(m)
       print(m,c,a-c,sum(w[m]['miss']<w['tv_only']['miss'] for w in q),sum(w[m]['miss']>w['tv_only']['miss'] for w in q),b-c,'%.1f'%((a-c)*100/(a-b)) if a!=b else '?',*[total(m,f) for f in ['tage','hitwrites','misswrites','install','banks','target']])
if __name__=='__main__':
 for label in sys.argv[1:]:report(label)
