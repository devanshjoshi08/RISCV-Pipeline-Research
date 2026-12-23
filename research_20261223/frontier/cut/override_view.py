import sys,csv,statistics,collections
groups=collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
 if int(r['miss'])>=100:groups[r['group'],r['target'],r['risk']].append(r)
print('group    target    risk   wins    losses    summed%    joint%   median%  #pos ≥.1')
for k,rs in groups.items():
 pct=lambda f:100*statistics.mean(int(r[f])/int(r['cycles']) for r in rs)
 joint=[100*int(r['joint'])/int(r['cycles']) for r in rs]
 print(f'{k[0]:9s} {k[1]:8s} {k[2]:4s}',*(f'{sum(int(r[f]) for r in rs):6d}' for f in ['win','loss']),f'{pct("profit")-pct("cost"):8.3f} {statistics.mean(joint):8.3f} {statistics.median(joint):8.3f}',sum(x>=.1 for x in joint))
