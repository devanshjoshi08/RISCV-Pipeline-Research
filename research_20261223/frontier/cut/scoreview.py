import sys,csv,statistics,collections
budget=int(sys.argv[2]) if len(sys.argv)>2 else 10
rows=[r for r in csv.DictReader(open(sys.argv[1])) if int(r['miss'])>=100 and int(r['budget'])==budget]
groups=collections.defaultdict(list)
for r in rows:groups[r['group'],r['target']].append(r)
print('group         target      count   miss%    late%  costly%  gain%   potential%  joint%')
for (grp,target),rs in groups.items():
 def mean(k,b):return 100*statistics.mean(int(r[k])/max(1,int(r[b])) for r in rs)
 print(f'{grp:12s} {target:10s} {len(rs):3d}',*(f'{mean(k,b):7.2f}' for k,b in [('errors','miss'),('slow','late'),('exposed','costly'),('value','gain'),('value','cycles')]),f'{mean("joint","cycles"):7.2f}' if rs[0]['joint']!='-1' else '')
