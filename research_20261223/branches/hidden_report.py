import sys,collections,csv,pathlib
from hidden_run import modes
def data(files):
 out={}
 for f in files:
  ds=pathlib.Path(f).stem.split('-',2)[-1]
  for r in csv.DictReader(open(f)):
    k=ds,r.pop('case'),int(r.pop('packed'))
    mode=modes[int(r.pop('mode'))];x=collections.Counter({key:int(v) for key,v in r.items()})
    assert x['n']==x['hidden']+x['hits']+x['target']
    assert x['hidden']==x['cold']+x['stable']+x['evicted']
    assert x['miss']==x['ntmiss']+x['tkmiss']
    out.setdefault(k,{})[mode]=x
 for v in out.values():
    for k in ['n','hidden','hits','target','cold','evicted','stable','affected','near']:assert len({m[k] for m in v.values()})==1
 return out
def report(files,detail=False):
 rows=data(files)
 for p in [0,1]:
   for ds in ['all',*sorted({k[0] for k in rows})]:
     z=[v for k,v in rows.items() if (k[0]==ds or ds=='all') and k[2]==p and 'visible' in v]
     if not z:continue
     base=collections.Counter()
     for v in z:base.update(v['visible'])
     print(p,ds,len(z),*[base[f] for f in ['hits','target','miss','hidden','stable','evicted']])
     print(' '.join('%s%+d'%(m,sum(r['visible']['miss']-r[m]['miss'] for r in z)) for m in z[0] if m!='visible' and all(m in r for r in z)))
     if detail and ds=='all':
       for k,v in rows.items():
         if k[2]==p:
           print(k[:2],v['visible']['miss'],*[v['visible']['miss']-r['miss'] for r in v.values()])
 return rows
if __name__=='__main__':report(sys.argv[1:])
