import csv,sys
from statistics import median,geometric_mean
from random import Random
labels=('full','norm','half','head','order','late')
def data(path):
    tab={}
    for v in csv.DictReader(open(path)):
        d={k:int(x)for k,x in v.items()}
        k=d['dim'],d['ef'],d['mode'],d['pf']
        z=tab.setdefault(k,{})
        assert d['rep']not in z
        z[d['rep']]=d
    assert len(tab)==3*12
    return tab
def report(path):
    a=data(path)
    def numbers(k):return [a[k][r]['ns']/a[k][r]['nq']/1000 for r in range(17)]
    print('dim ef mode pf median_us min_us max_us pops reads tails fraction waves peak')
    for k,t in sorted(a.items()):
        x=t[0];ns=numbers(k)
        for field in ('pops','reads','tails','waves','peak','digest'):
            assert len({y[field]for y in t.values()})==1
        print(k[0],k[1],labels[k[2]],k[3],*['%.3f'%v for v in [median(ns),min(ns),max(ns),*[x[q]/x['nq']for q in ('pops','reads','tails')],x['tails']/x['reads'],x['waves']/x['nq']]],x['peak'])
    print('dim ef step competitor competitor_pf target target_pf speed_geomean p025 p975 faster')
    for d,e in sorted(set(k[:2]for k in a)):
        keys={k:a[k][0] for k in a if k[:2]==(d,e)}
        for v in ('pops','reads','digest'):
            assert len({x[v]for x in keys.values()})==1
        def pick(ids):
            return min((k for k in keys if k[2]in ids),key=lambda k:median(numbers(k)))
        direct=pick((0,1));partial=pick((2,));eager=pick((3,4));lazy=pick((5,))
        for name,src,tgt in [('dim',direct,partial),('eager',direct,eager),('late',direct,lazy),('defer',eager,lazy)]:
            ratios=[x/y for x,y in zip(numbers(src),numbers(tgt))]
            rng=Random(99122)
            draws=sorted(geometric_mean(rng.choices(ratios,k=len(ratios))) for i in range(3000))
            print(d,e,name,labels[src[2]],src[3],labels[tgt[2]],tgt[3],*['%.4f'%v for v in (geometric_mean(ratios),draws[74],draws[2924])],sum(q>1 for q in ratios))
if __name__=='__main__':
    for f in sys.argv[1:]:report(f)
