import csv,sys,collections
d=collections.defaultdict(collections.Counter)
for fn in sys.argv[1:]:
 for r in csv.DictReader(open(fn)):
  w=r.pop('window'); d[int(r.pop('key')),int(r.pop('mode'))].update({k:int(v) for k,v in r.items()})
print('ctx    miss charge  oracle charge/miss/diff  saved cost, misses (16/unweighted 16/weighted 16/differential 32/weighted 32/unweighted)')
for k in range(9):
 r=d[k,0]; print(k,r['miss'],r['charge'],r['oracle_charge'],r['oracle_misses'],r['oracle_differential'],' '.join(str(d[k,m]['saved_charge'])+'/'+str(d[k,m]['saved_misses']) for m in range(5)))
