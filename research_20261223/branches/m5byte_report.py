import csv,statistics as s,sys
from collections import defaultdict
for fn in sys.argv[1:]or ['m5byte.csv']:
 m=defaultdict(lambda:defaultdict(dict))
 for r in csv.DictReader(open(fn)):
   m[int(r['kind'])][int(r['trial'])][int(r['offset'])]=float(r['ns'])
 print(fn)
 for k,t in sorted(m.items()):
   ratio=lambda r,j:r[j]/s.median(r[q]for q in range(16,64))
   print(k,len(t),round(s.median(r[q]for q in range(16,64)for r in t.values())),*[round(100*s.median(ratio(r,j)for r in t.values()))for j in range(0,17)])
