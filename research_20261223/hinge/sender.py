import sys,csv
from collections import defaultdict
from statistics import median
for path in sys.argv[1:]:
    print(path)
    t=defaultdict(list)
    for row in csv.DictReader(open(path)):
        for k in ['ns','sender','reader']:
            t[k,int(row['pace']),int(row['delay'])].append(float(row[k]))
    print('key pace',' '.join(map(str,sorted({x for k,m,x in t}))))
    for key in ['ns','sender','reader']:
        for pace in sorted({mode for key1,mode,x in t}):
            print(key,pace,*[round(median(t[k,m,x]),1)for k,m,x in sorted(t)if k==key and m==pace])
