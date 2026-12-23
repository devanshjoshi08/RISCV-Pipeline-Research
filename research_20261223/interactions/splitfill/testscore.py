import csv,sys
from score import here,rows
def score(suite):
    prior=rows(here/f'bound_{suite}.csv')
    with (here/f'test_{suite}.csv').open()as f:
        results=[{k:v if k in ('name','type','mode')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
    print('Suite',suite)
    modes=list(dict.fromkeys(r['mode']for r in results))
    for pf in (0,1):
        ref={r['name']:r for r in prior if r['pf']==pf and r['gran']==16}
        read=lambda mode:{r['name']:r for r in results if r['pf']==pf and r['mode']==mode}
        base=read('lru')
        for n,r in ref.items():
            for k,m in [('miss','miss'),('load','reads'),('store','writes'),('roi','roi'),('pre','prefetch')]:
                assert r[k]==base[n][m],(n,k,r[k],base[n][m])
            if not pf:assert r['m9']==read('nine')[n]['miss']
        print('PF',pf,'mode missDelta rfoDelta netSaved fills shared oldhit refill refillw saved+/N best worst')
        for mode in modes:
            d=read(mode)
            assert list(d)==list(base)
            for n,r in d.items():
                for k in ['roi','reads','writes']:assert r[k]==base[n][k]
            def measure(r,k):
                return r[k]if k!='traffic'else r['miss']+r['rfo']+r['prefetch']
            def delta(n,k):return (measure(base[n],k)-measure(d[n],k))*1000/base[n]['roi']
            def metric(k,difference=True):
                return round(sum((delta(n,k) if difference else measure(r,k)*1000/r['roi'])for n,r in d.items())/len(d),4)
            top=sorted([(round(delta(n,'traffic'),3),n.split('.')[0])for n in d])
            print(mode,*[metric(k)for k in ('miss','rfo','traffic')],*[metric(k,False)for k in ('traffic','shared','oldhit','refill','refillw')],sum(x[0]>0 for x in top),'/',len(top),top[-1],top[0])
        for n in base:
            if 'web_0_0' in n:
                print(n,'model, MPKI, store/fills, prefetch, shared, oldhit, refill, refillw')
                for mode in modes:
                    r=read(mode)[n]
                    print(mode,*[round(r[k]*1000/r['roi'],4)for k in ('miss','rfo','prefetch','shared','oldhit','refill','refillw')])
if __name__=='__main__':
    for s in sys.argv[1:]or ['spec26','cbp','cbp_extra']:score(s)
