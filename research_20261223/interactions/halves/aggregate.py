from collections import Counter,defaultdict
import sys,csv
for f in sys.argv[1:]:
 print(f)
 d=defaultdict(Counter)
 for row in csv.DictReader(open(f)):
    n=row.pop('name');k=row.pop('stream');width=int(row.pop('width'));wb=row.pop('writeback');pc=row.pop('pc')
    if pc!='0':
        print('exception',n,k,width,wb,pc,'asc',row['ascending'],row['firstAsc'],'neither',row['bad'],row['firstBad']);continue
    for key in ((k,width),(k,0)):
        d[key].update({x:int(v) for x,v in row.items()})
 print('stream width pairs supported descOnly ascOnly tie neither dualDesc dualAsc dualBad')
 for key in sorted(d):
    print(*key,*(d[key][n] for n in ('pairs','observed','descending','ascending','tie','bad','dualDesc','dualAsc','dualBad')))
