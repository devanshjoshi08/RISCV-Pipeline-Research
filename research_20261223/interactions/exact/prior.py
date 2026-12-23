import csv,sys
from collections import defaultdict
for f in sys.argv[1:]:
 d=defaultdict(dict)
 for r in csv.DictReader(open(f)):
    if r['scope'] in ('site','overall'):
        k=(r['name'],r['policy'],r['scope'])
        delta=int(r['earned'])-int(r['lost'])-8*int(r['breaks'])
        d[k][r['key']]=round(100*delta/int(r['cycles']),3)
 for k,x in d.items():print(*k,*x.values())
