"""Bit-parallel replay of mapped LUT outputs against the original Icarus vectors."""
from readcone import D
from functools import lru_cache
import json,sys
def check(d):
    mod=json.loads((d/'lut.json').read_text())['modules']['cone']
    ports=mod['ports']
    rows=[[int(t,16) for t in line.split()] for line in (d/'vectors.dat').read_text().splitlines()]
    def col(j,i):return sum(((r[j]>>i)&1)<<a for a,r in enumerate(rows))
    ones=(1<<len(rows))-1
    inp={'0':0,'1':ones}
    for j,k in enumerate(['p','low','data']):
        for i,v in enumerate(ports[k]['bits']):inp[v]=col(j,i)
    dag={}
    for c in mod['cells'].values():
        assert c['type']=='$lut'
        p=c['connections'];dag[p['Y'][0]]=p['A'],int(c['parameters']['LUT'],2)
    @lru_cache(None)
    def value(v):
        if v in inp:return inp[v]
        terms,mask=dag[v]
        state=[ones if (mask>>i)&1 else 0 for i in range(1<<len(terms))]
        for q in terms:
            ctl=value(q)
            state=[(a&~ctl)|(b&ctl) for a,b in zip(state[::2],state[1::2])]
        return state[0]
    for i,v in enumerate(ports['out']['bits']):
        assert value(v)==col(3,i),(d.name,i)
    print(d.name,len(rows))
if __name__=='__main__':
    for k in sys.argv[1:] or ['raw','relative','aligned','bank0','bank2','wide0','wide2','pack0']:check(D/k)
