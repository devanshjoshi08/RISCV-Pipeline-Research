import csv,sys
from collections import Counter,defaultdict
for path in sys.argv[1:]:
 d=defaultdict(Counter);names=[]
 for r in csv.DictReader(open(path)):
    n,m=r.pop("name"),r.pop("policy");z=int(r.pop("depth"));r={k:int(v) for k,v in r.items()}
    if n not in names:names.append(n)
    for name in [n,'all']:
        t=d[name,m];t["events"]+=r['cond'];t["errors"]+=r['miss'];t["charge"]+=r['cost']
        if z<=8:
            t.update(r);t['m'+str(min(z,3))]+=r['miss']
            if z>=2:t['deep']+=r['small'];t['dcost']+=r['cost']
 print(path,len(names))
 print('policy      n     cond   errors     d0      d1      d2     d3+     all     cost       small     deep  near  flag')
 for name,m in [('all',m) for a,m in d if a=='all']+[(n,'phys') for n in names]:
    v=d[name,m];f=2000*(len(names) if name=='all' else 1)
    print('%-11s'% (m if name=='all' else name),r'%4.1f%%'%(100*v['cond']/v['events']),*(f"{v[k]/f:7.3f}" for k in ('errors','m0','m1','m2','m3','miss')),f"{100*v['cost']/v['charge']:6.2f}%",*(f"{v[k]/f:7.3f}" for k in ('small','deep','near','flag')))
