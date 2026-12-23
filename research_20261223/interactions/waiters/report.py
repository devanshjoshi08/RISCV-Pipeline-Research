import csv,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def report(suite):
    with (here/(suite+'.csv')).open()as f:
        data=[{k:v if k in ('name','mode')else int(v)for k,v in r.items()}for r in csv.DictReader(f)]
    groups={}
    for r in data:
        mode=(r['mode'],r['penalty'])
        groups.setdefault(mode,{})[r['name']]=r
        assert r['dead']+r['reused']==r['closed']<=r['eligible']
        assert r['correct']+r['censored']<=r['bypass']
        assert r['mode']!='ideal'or(r['bypass']==r['correct']and r['extra']==0)
    print(suite)
    lru=groups['lru',0]
    def tot(d,k):return sum(r[k]for r in d.values())
    def rate(d,k):return round(tot(d,k)*1e3/tot(d,'roi'),4)
    def net(d,n):
        r=d[n]
        return round((r['saved']-r['extra'])*1e3/r['roi'],4)
    for k in ('fills','eligible','closed','dead','multiDead','fullDead','next4','store'):
        print(k,rate(lru,k))
    print('mode pen bypass correct saved extra net/KI +/N')
    for mode,d in groups.items():
        assert list(d)==list(lru)
        print(*mode,*[rate(d,k)for k in ('bypass','correct','saved','extra')],round((tot(d,'saved')-tot(d,'extra'))*1e3/tot(d,'roi'),4),sum(net(d,n)>0 for n in d))
    print('net by workload','ideal pc count offset time merged foot suffix @4')
    for n in lru:
        print(n,net(groups['ideal',0],n),*[net(d,n)for mode,d in groups.items()if mode[1]==4])
if __name__=='__main__':
    for s in sys.argv[1:]or ['spec26']:report(s)
