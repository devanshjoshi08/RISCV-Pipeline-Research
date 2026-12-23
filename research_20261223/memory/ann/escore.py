import csv,sys
from collections import Counter,defaultdict
for name in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(name)):
  r={k:int(x)for k,x in row.items()};k=r['ef'],r['slots']
  d[k].update(r);d[k]['q']+=1
 print(name,'ef slots full/group/required lines; volume now ideal eager full batches')
 for k,c in sorted(d.items()):
  print(*k,*(f'{c[f]/c["q"]:.1f}'for f in ('full','cluster','mandatory','volume','immediate','ideal','eager','fullrounds')))
