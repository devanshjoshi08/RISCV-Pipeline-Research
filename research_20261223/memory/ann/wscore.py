import csv,sys
from collections import defaultdict,Counter
for name in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(name)):
    k=int(row['ef']),row['policy']
    d[k].update({f:int(q)for f,q in row.items()if f!='policy'});d[k]['n']+=1
 print(name,'ef mode | lines/q groups/q | waves/q K=2,4,8,12,16,24,32,64,128')
 for (ef,mode),c in sorted(d.items()):
    print(ef,mode,'|',*(f'{c[f]/c["n"]:.1f}'for f in ('lines','groups')),'|',*(f'{c[f"w{x}"]/c["n"]:.1f}'for x in (2,4,8,12,16,24,32,64,128)))
