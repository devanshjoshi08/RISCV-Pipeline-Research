import sys,csv
from collections import defaultdict
from statistics import mean
from math import sqrt
by=defaultdict(list)
for f in sys.argv[1:]:
    for row in csv.DictReader(open(f)):
        key=tuple(int(row[k]) for k in ['case','age','R'])
        by[key].append({k:float(v) for k,v in row.items()})
print('case age R n m p_rows q_rows both_cert dense base two_stage sparse upper gain mcse')
for key,v in sorted(by.items()):
    print(*key,len(v),*['%.5f'%mean(r[k] for r in v) for k in 'm p_rows q_rows both_cert dense base two_stage joint_sparse mixed_upper'.split()], '%.5f'%mean(r['joint_sparse']-r['base'] for r in v), '%.6f'%(sqrt(sum(r['mcse']**2 for r in v))/len(v)))
