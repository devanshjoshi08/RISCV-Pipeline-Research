import sys,csv,collections,statistics,pathlib
for path in sys.argv[1:]:
  gs=collections.defaultdict(lambda:collections.defaultdict(dict))
  for r in csv.DictReader(open(path)):gs[r['stage']][r['trace']][int(r['mode'])]=r
  print(path,'cycles per base % Δwa1, Δwa2, Δexact, Δfwd. all-hit gain% base,wa2,exact,fwd. Gate residual pp corresponding. Deep load count Δ%. store RFO waits.')
  def values(d):
    x=lambda m,k='cycles':int(d[m][k])
    rd=lambda m,k:100*(x(m)-x(m,k))/x(m)
    assert all(x(2,k)>=x(1,k) for k in ['cycles','flat','d384','gated'])
    assert all(x(3,k)>=x(4,k) for k in ['cycles','flat','d384','gated'])
    return [*(100*(x(m)/x(0)-1) for m in range(1,5)),*(rd(m,'flat') for m in [0,2,3,4]),*(rd(m,'flat')-rd(m,'gated') for m in [0,2,3,4]),100*(x(2,'dram')-x(0,'dram'))/max(1,x(0,'dram')),x(2,'held')]
  def show(k,v):print(f'{k:23}',*(f'{x:5.1f}'for x in v))
  for s,ts in gs.items():
    out=[]
    for t,d in ts.items():
      if len(d)!=5:continue
      v=values(d);show(t,v);out.append(v)
    if out:show(s+' '+str(len(out)),map(statistics.mean,zip(*out)))
  for mode,file in [(1,'normal_alloc'),(2,'normal_rfo')]:
    p=pathlib.Path('../frontier/cut')/(file+'.csv')
    if not p.exists():continue
    total=bad=0
    for r in csv.DictReader(p.open()):
       for ts in gs.values():
          d=ts.get(r['name'])
          if not d or mode not in d:continue
          total+=1
          if d[mode]['cycles']!=r['cycles']:
             bad+=1;print('mismatch',r['name'],d[mode]['cycles'],r['cycles'])
    print('WA',mode,'Frontier independent matches',total-bad,'/',total)
