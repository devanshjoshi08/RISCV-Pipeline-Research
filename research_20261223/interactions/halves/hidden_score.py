import csv,sys
from collections import Counter,defaultdict
for p in sys.argv[1:]:
 print(p,'group type events words overwritten subsequent_read match known_prior changed rescued new_errors')
 s=defaultdict(Counter)
 for r in csv.DictReader(open(p)):
    n=r.pop('name');k=r.pop('hypothesis');phase='first' if n.endswith('_0') else 'later'
    s[phase,k].update({x:int(v) for x,v in r.items()})
 for key,v in sorted(s.items()):print(*key,*(v[z] for z in 'events words overwritten subsequent_read match known_prior changed rescued new_errors'.split()))
