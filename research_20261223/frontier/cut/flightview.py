import csv,itertools,sys,statistics
reference={(r['name'],r['policy']):int(r['joint']) for r in csv.DictReader(open('service.csv')) if r['regime']=='base'}
data=[]
print('trace              random   pc   age state   fan  risk mixed error  bad  opt  br% bad%')
for name,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:r['name']):
 rows={r['policy']:r for r in items}
 if len(rows) not in (10,13):continue
 if sys.argv[1] in ('flight.csv','future.csv'):
  for k,q in [('pc','base_pc'),('random','random'),('credit','base_oracle')]:
   assert int(rows[k]['joint'])==reference[name,q]
 r=rows['pc']
 vals=[100*int(v['joint'])/int(v['cycles']) for v in rows.values()]+[100*int(r[k])/max(1,int(r['misses'])) for k in ['branch','wrong']]
 data.append(vals)
 print(f'{name[:17]:17s}',*(f'{x:5.2f}' for x in vals))
for fn in [statistics.mean,statistics.median]:
 print(f'{fn.__name__:17s}',*(f'{fn(col):5.2f}' for col in zip(*data)))
