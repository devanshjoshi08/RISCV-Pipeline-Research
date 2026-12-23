import csv,sys,statistics as st,random
from collections import defaultdict
def report(path):
    rows=defaultdict(dict)
    for t in csv.DictReader(open(path)):
        d={k:int(v) for k,v in t.items()}
        key=d['chains'],d['lead'],d['method'],int(d['hint']!=d['demand']) if d['method'] else 0
        k=d['rep'],d['demand']
        assert k not in rows[key]
        rows[key][k]=d['ns']/d['steps']
    methods=('nop','prfm','xzr','tmp','l2','stream')
    print(path)
    print('chains lead method cross median_ns speed_vs_empty speed_vs_L1 speed_vs_tmp')
    for key,z in sorted(rows.items()):
        c,l,m,d=key
        assert len(z)==22
        gain=lambda r,t:st.geometric_mean(rows[c,l,r,t][k]/z[k]for k in z)
        print(c,l,methods[m],d,*['%.4f'%x for x in (st.median(z.values()),gain(0,0),gain(1,d),gain(3,d))])
    print('chains lead cross ratio_L1_over_XZR low high faster_of_11 ratio_tmp_over_XZR low high faster_of_11')
    for c,l,m,d in sorted(rows):
        if m!=2:continue
        z=rows[c,l,m,d];a=[]
        for k in (1,3):
            ref=rows[c,l,k,d]
            v=[st.geometric_mean(ref[r,h]/z[r,h] for h in (0,64))for r in range(11)]
            rand=random.Random(217807)
            q=sorted(st.geometric_mean(rand.choices(v,k=11))for _ in range(3000))
            a.extend(['%.4f'%x for x in (st.geometric_mean(v),q[74],q[2924])]+[sum(x>1 for x in v)])
        print(c,l,d,*a)
for f in sys.argv[1:]:report(f)
