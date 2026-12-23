"""Extract Berti burst site counts and check exact callback equivalence."""
import csv,hashlib,json
from pathlib import Path
def rows(file):
    return {(int(r['policy']),int(r['alt_stops'])):r for r in csv.DictReader(open(file))}
z=rows('zig_gate.csv');native=rows('warm_gate.csv')
for c in (0,1):
    roi=json.loads(Path('zig'+str(c)+'.json').read_text())
    digest=hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
    assert digest==z[4,c]['roi']
    for k in z[4,c]:
        if k=='policy':continue
        assert z[4,c][k]==z[6,c][k],(c,k)
        assert z[5,c][k]==native[0,c][k],(c,k)
sums={};high={}
for r in csv.reader(open('zig_gate.log')):
    if r[0]=='highva':
        p,c,a,b=map(int,r[1:]);high[p,c,1]=a;high[p,c,0]=b
    if r[0]!='site':continue
    p,c,fast,site=map(int,r[1:5]);tested,bad,negative,ready,issued,invalid,outside,upper=map(int,r[5:13])
    if site<2:assert bad==0
    if p==6:assert invalid==0
    assert upper<=outside<=invalid<=ready<=bad
    key=p,c,fast
    old=sums.setdefault(key,[0]*8)
    for i,v in enumerate((tested,bad,negative,ready,issued,invalid,outside,upper)):old[i]+=v
print('policy,alt_stops,warm,indices,outside_range,negative,aliased_undemanded,bursts,invalid_bursts,invalid_crosspage,invalid_highbit,pythia_highbit')
for k in sorted(sums):
    print(*k,*sums[k],high[k],sep=',')
