from collections import defaultdict
from statistics import median
import csv,sys
def tab(f):
    by=defaultdict(list);err=defaultdict(list)
    for r in csv.DictReader(open(f)):
        typ,n,k=r['type'],int(r['n']),int(r['rows'])
        by[typ,n,k].append(float(r['ms']))
        if r['max_delta']:err[typ,n,k].append(float(r['max_delta']))
    return {k:median(a)for k,a in by.items()},{k:max(a)for k,a in err.items()}
for f in sys.argv[1:]:
    m,e=tab(f)
    print(f)
    for g,n in [('head',256),('body',64),('body',128),('body',256)]:
        print(g,n,'ms',' '.join('%d=%.3f'%(k,m[x,v,k])for x,v,k in sorted(m)if x==g and v==n))
        print('changes',' '.join('%d=%.5g'%(k,e[x,v,k])for x,v,k in sorted(e)if x==g and v==n and e[x,v,k]))
    print('n K direct/state serial dense square overlap needed_accept')
    head=lambda k:m['head',256,k]
    for g,n,k in sorted(m):
        if g!='body'or k==1:continue
        body=m[g,n,k];direct=m[g,n,1]+head(1)
        overlap=body+head(2*k)
        print(n,k,*['%.3f'%a for a in [direct,body+2*head(k),body+head(k)+head(n),body+head(k*(k+1)),overlap,overlap/direct]])
