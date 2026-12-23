import sys,csv
from collections import defaultdict
from statistics import mean
from math import sqrt
by=defaultdict(list)
for f in sys.argv[1:]:
    for row in csv.DictReader(open(f)):
        key=tuple(int(row[k]) for k in ['case','age','R'])
        by[key].append({k:float(v) for k,v in row.items()})
print('case age R n m mean_rows p_cert both_cert dense dense_two base sparse gain MCse')
for key,v in sorted(by.items()):
    print(*key,len(v),*['%.5f'%mean(r[k] for r in v) for k in 'm mean_rows p_cert both_cert dense dense_two base two_stage'.split()], '%.5f'%mean(r['two_stage']-r['base'] for r in v), '%.6f'%(sqrt(sum(r['mcse']**2 for r in v))/len(v)))
