import sys,csv
from collections import defaultdict
from statistics import mean
by=defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    by[r['seed'],int(r['age']),int(r['R'])].append(r)
print('seed age R n T prompt m conf dense race dp p_rows q_rows p K1 K2 K4 K8')
for k,r in sorted(by.items()):
    print(*k,len(r),r[0]['T'],r[0]['ct'],*['%.4f'%mean(float(x[f]) for x in r) for f in 'm conf dense race dp p_rows q_rows rows K1 K2 K4 K8'.split()])
