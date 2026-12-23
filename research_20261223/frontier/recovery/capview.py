import csv,itertools,statistics,sys
ref={r['name']:int(r['cycles']) for r in csv.DictReader(open('normal.csv'))}
data=[]
for name,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:r['name']):
 rows=list(items)
 if len(rows)!=6:continue
 baseline=int(rows[4]['cycles'])
 if rows[4]['rob']=='384':assert ref[name]==baseline,name
 delta=[100*(int(row['cycles'])/baseline-1) for row in rows]
 print(f'{name[:20]:20s}',*(f'{x:6.2f}' for x in delta))
 data.append(delta)
if data:
 for fn in [statistics.mean,statistics.median,max]:
  print(f'{fn.__name__:20s}',*(f'{fn(col):6.2f}' for col in zip(*data)))
