"""Frozen B14 outcome accounting. Compare the same BTB-visible events.
Use exact per-member counts even if a compressed prefix ends before 6M.
"""
from hidden_factor import *
def read(size):
  expected={r['name']:r for r in csv.DictReader(open('hidden_late.csv'))}
  assert len(expected)==12
  q={}
  for p in ('','NT','HB','HBNT'):
    for (ds,n,pack),modeset in get(f'Last{p}{size}').items():
      assert pack==1 and ds=='gtrace_last' and n in expected
      for m,v in modeset.items():
        assert v['entries']==size and v['delay']==64 and v['start']==int(expected[n]['warmup'])
        if m=='assert_low' and p.startswith('HB'):
          assert v['updates']==v['n']
        if m=='assert_low' and not p.startswith('HB'):
          assert v['updates']==v['hits']+v['target']
        k=(p+'_' if p else '')+m
        assert k not in q.setdefault(n,{})
        q[n][k]=v
  for n,w in q.items():
    for field in ['n','hidden','cold','stable','evicted','hits','target','start']:
      assert len({v[field] for v in w.values()})==1
  return q,{n:int(r['roi']) for n,r in expected.items()}
def rows(size):
  q,counts=read(size)
  comps=[
    ('assert_low','tv_only nr_skip bim_restore ta_vis'),
    ('raw_hit','raw_only raw_skip raw_all'),
    ('NT_assert_low','NT_tv_only NT_nr_skip NT_ta_vis'),
    ('HB_assert_low','tv_only nr_skip ta_vis assert_low'),
    ('HBNT_assert_low','NT_tv_only NT_nr_skip NT_ta_vis NT_assert_low'),
    ('NT_assert_low','assert_low'),
    ('raw_hit','assert_low')
  ]
  out=[]
  for c,vs in comps:
    for b in vs.split():
      for n,w in q.items():
        if b not in w or c not in w:continue
        base,proposed=w[b],w[c]
        dt=base['miss']-proposed['miss']
        out.append(dict(size=size,policy=c,control=b,case=n,roi=counts[n],hits=base['hits'],hidden=base['hidden'],target=base['target'],base=base['miss'],proposed=proposed['miss'],gain=dt,nt_gain=base['ntmiss']-proposed['ntmiss'],tk_gain=base['tkmiss']-proposed['tkmiss'],mpki=dt*1000/counts[n]))
  return out
def summary(ls):
  pairs={}
  for r in ls:pairs.setdefault((r['size'],r['policy'],r['control']),[]).append(r)
  print('size policy control n + - hitmiss target saved gain% incl_target% median_dMPKI worst best')
  for key,g in pairs.items():
    def total(k):return sum(x[k] for x in g)
    ds=[x['gain'] for x in g]
    gain=total('gain')
    print(*key,len(ds),sum(x>0 for x in ds),sum(x<0 for x in ds),total('base'),total('target'),gain,'%.2f'%(gain*100/total('base')),'%.2f'%(gain*100/(total('base')+total('target'))),'%.4f'%(median(x['mpki'] for x in g)),min(ds),max(ds))
  if len(ls)==2*12*20:
    with open('hidden_late_results.csv','w') as f:
      out=csv.DictWriter(f,fieldnames=list(ls[0]))
      out.writeheader();out.writerows(ls)
if __name__=='__main__':summary(rows(4096)+rows(16384))
