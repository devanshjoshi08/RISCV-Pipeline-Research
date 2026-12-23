from pathlib import Path
from collections import Counter
import csv,itertools as it,statistics
D=Path(__file__).resolve().parent
def read(name):return [{k:int(v)for k,v in r.items()} for r in csv.DictReader((D/(name+'.csv')).open())]
def rank(cols):
    piv={}
    for b in cols:
        while b:
            k=b.bit_length()
            if k not in piv:piv[k]=b;break
            b^=piv[k]
    return len(piv)
for n in ('legacy64','legacy192'):
    a=read(n)
    assert len(a)==3000 and all(r['live']==r['exposed']for r in a)
    print(n,len(a),'single-bit invisible',sum(not r['exposed']for r in a),'tag-only invisible',sum(not r['tag']for r in a))
a=read('raw')[:-1];p=read('pairs')
cols=[(r['dtag']<<10)|r['dindex']for r in a];count=Counter(cols)
print('new',len(a),'single-bit invisible',sum(not r['exposed']for r in a),'tag-only invisible',sum(not r['dtag']for r in a))
print('blind ages below 200',*[r['age']for r in a if r['age']<200 and not r['exposed']])
print('rank of first k age columns',[(k,rank(cols[:k]))for k in (10,14,15,20,23,24,25,30,35,45,50,100,500,5000)])
print('distinct nonzero one-bit signatures',len(count)-1)
for l in [5,10,15,20,25]:
    window=[rank(cols[j:j+l])for j in range(0,5001-l,5)]
    print('aligned window',l,'min mean max',min(window),round(statistics.mean(window),3),max(window),'zeros',window.count(0))
print('Raw five-bit event invisible ages',*[j for j in range(1000)if not any(cols[5*j:5*j+5])])
for dst,group in it.groupby(p,key=lambda r:r['branch_target']):
    rows=list(group)[:-1]
    v=[r['intervening']for r in rows if r['live']and not r['different']]
    print('target',hex(dst),'aligned skip',((dst-0x1008)//4),'blind',len(v),'first',v[:10])
