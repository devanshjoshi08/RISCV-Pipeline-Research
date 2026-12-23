import statistics as s,csv,sys
from collections import defaultdict
for fn in sys.argv[1:]or ['m5align.csv']:
 d=defaultdict(lambda:defaultdict(dict))
 for r in csv.DictReader(open(fn)):d[int(r['kind'])][int(r['trial'])][int(r['offset'])]=float(r['ns'])
 print(fn)
 for k,t in sorted(d.items()):
    ratio=lambda r:s.mean([r[8],r[72]])/s.median([r[j] for j in (24,40,56,88,104,120)])
    a=[ratio(r)for r in t.values()]
    print(k,len(t),' '.join(str(round(s.median(r[j] for r in t.values()))) for j in sorted(next(iter(t.values())))),round(s.median(a),3),sum(z>1 for z in a))
