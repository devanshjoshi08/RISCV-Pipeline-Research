"""Dependency and paired timing diagnostics. Each panel keeps its own denominator."""
from pathlib import Path
import csv,statistics as st
D=Path(__file__).resolve().parent
def read(s):return list(csv.DictReader((D/(s+'.csv')).open()))
t=read('transfer');p=read('timing')
assert len(t)==46 and len(p)==76
print('DEPENDENCY')
for m in ('local','deep'):
    rows=[x for x in t if x['method']==m]
    print(m,sum(x['remap_sha']==x['truth_sha']for x in rows),'identical of',len(rows))
    a={k:sum(int(x[k])for x in rows)for k in list(rows[0])[6:]}
    print(a)
    for k,h in [('exact','changed'),('edge_exact','edge_changed'),('add','new'),('drop','old')]:
        print(k,h,'pooled',round(100*a[k]/a[h],3),'mean',round(100*st.mean(int(x[k])/int(x[h])for x in rows if int(x[h])),3))
print('TIMING')
g={}
for x in p:
    row=g.setdefault(x['name'],{})
    assert x['mode']not in row
    row[x['mode']]=float(x['gain'])
print('name raw byte local deep delta[byte/local/deep] (percentage points)')
for k,v in g.items():
    assert sorted(v)==sorted(['raw','byte','local','deep'])
    print(k,*(round(i,4)for i in list(v.values())+[v[m]-v['raw']for m in ['byte','local','deep']]))
for m in ('local','deep'):
    print(m)
    for label,seq in [('all',list(g)),('distinct',[k for k,v in g.items()if v['byte']!=v['raw']]),('over1',[k for k,v in g.items()if abs(v['byte']-v['raw'])>1])]:
        err=[abs(g[k]['byte']-g[k][m])for k in seq]
        hits=sum((g[k][m]-g[k]['raw'])*(g[k]['byte']-g[k]['raw'])>0 for k in seq)
        flip=sum((g[k][m]-g[k]['raw'])*(g[k]['byte']-g[k]['raw'])<0 for k in seq)
        print(label,len(seq),'matching sign',hits,'flipped',flip,'mean med max abs error',*(round(z,4)for z in [st.mean(err),st.median(err),max(err)]))
