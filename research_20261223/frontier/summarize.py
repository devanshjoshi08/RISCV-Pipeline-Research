import csv,itertools,sys,statistics
for file in sys.argv[1:]:
 groups={}
 for k,g in itertools.groupby(csv.DictReader(open(file)),lambda r:(r['window'],r['cap'])):
  rows={r['policy']:r for r in g}
  cy=lambda p:int(rows[p]['cycles'])
  keys=['base','atr','atrpc','pri','spec','direct32','lit32','direct64','lit32p2','lit32p4','lit32read','lit0']
  if not groups:print(file,*[k.rjust(9) for k in keys],'(speedup over atrpc, pct)')
  vals=[cy('atrpc')/cy(p) for p in keys]
  groups.setdefault(k[1],[]).append(vals)
  print(f'{k[0]:>15s}',k[1],*(f'{100*(v-1):8.2f}' for v in vals),f'mpki={1e3*int(rows["base"]["branch_misses"])/int(rows["base"]["n"]):.2f}')
 for cap,v in groups.items():
  print(f'{"gmean":>15s}',cap,*(f'{100*(statistics.geometric_mean(x)-1):8.2f}' for x in zip(*v)))
