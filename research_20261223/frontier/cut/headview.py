import csv,itertools,sys,statistics
references={(r['name'],r['policy']):int(r['joint']) for r in csv.DictReader(open('service.csv')) if r['regime']=='base'}
data=[]
print('trace              random   any stall  clip  time  both  link    pc oracle hidden branch')
for name,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:r['name']):
 rows={r['policy']:r for r in items}
 if len(rows)!=9:continue
 if sys.argv[1]=='head.csv':
  for k,q in [('creditpc','base_pc'),('random','random'),('oracle','base_oracle')]:
   assert int(rows[k]['joint'])==references[name,q]
 r=rows['creditpc']
 vals=[100*int(v['joint'])/int(v['cycles']) for v in rows.values()]+[100*int(r[k])/max(1,int(r['total'])) for k in ['hiddencost','linkedhidden']]
 data.append(vals)
 print(f'{name[:17]:17s}',*(f'{x:5.2f}' for x in vals))
for fn in [statistics.mean,statistics.median]:
 print(f'{fn.__name__:17s}',*(f'{fn(col):5.2f}' for col in zip(*data)))
