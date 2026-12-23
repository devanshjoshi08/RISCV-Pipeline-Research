import sys,csv,statistics,itertools
rows=list(csv.DictReader(open(sys.argv[1])))
groups=['base','half','perfect']
for regime in groups:
 print('regime',regime)
 values=[]
 for name,it in itertools.groupby(rows,lambda r:r['name']):
  data={r['policy']:r for r in it if r['regime']==regime}
  if len(data)!=7:continue
  t=int(data['random']['cycles'])
  assert len({(r['requests'],r['discount']) for r in data.values()})==1
  pct=lambda k:100*int(data[k]['joint'])/max(1,t)
  result=[pct(k) for k in ['random','base_pc','half_pc','perfect_pc','base_oracle','half_oracle','perfect_oracle']]
  result.extend([pct(regime+'_pc')-pct('base_pc'),pct(regime+'_oracle')-pct('base_oracle')])
  values.append(result)
  if len(sys.argv)>2 and regime==sys.argv[2]:print(f'{name[:18]:18s}',*(f'{x:5.2f}' for x in result))
 for fn in [statistics.mean,statistics.median]:
  print(f'{fn.__name__:18s}',*(f'{fn(col):5.2f}' for col in zip(*values)))
