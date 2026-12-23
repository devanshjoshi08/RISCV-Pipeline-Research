from pathlib import Path
import csv,sys,statistics as st
D=Path(__file__).resolve().parent
def group(n):
    return next((k for k in ['spec26','gtrace_v2','server']if n.startswith(k+'_')),'cbp')
def report(name):
    data=list(csv.DictReader((D/(name+'.csv')).open()));cases={r['trace']for r in data}
    print(name,len(cases),'cases')
    for mode in dict.fromkeys(r['mode']for r in data):
        v=[r for r in data if r['mode']==mode]
        ref={r['trace']:r for r in v if r['policy']=='base'}
        assert len(ref)==len(cases)
        groups=sorted({group(t)for t in cases})
        print(mode,'base',sum(int(r['ref'])for r in ref.values()),'bits, pooled saved, wins, losses, median, excl. 2 best, budgets by',groups)
        for p in dict.fromkeys(r['policy']for r in v if r['policy']!='base'):
            t=[r for r in v if r['policy']==p]
            assert len(t)==len(ref)
            for r in t:
                assert r['ref']==ref[r['trace']]['ref']
                assert int(r['diff'])>=abs(int(r['ref'])-int(r['errors']))
            d={r['trace']:int(r['ref'])-int(r['errors'])for r in t}
            gains=sorted(d.values())
            print(p,t[0]['bits'],sum(gains),sum(x>0 for x in gains),sum(x<0 for x in gains),st.median(gains),sum(gains[:-2]),*[sum(v for k,v in d.items()if group(k)==s)for s in groups])
        for k in ['1','3']:
            db={(r['trace'],r['policy']):int(r['errors'])for r in v}
            if all((t,'pc'+k)in db for t in cases):
                d=[db[t,'pc'+k]-db[t,'key'+k]for t in cases]
                print('key'+k,'vs PC',sum(d),sum(x>0 for x in d),sum(x<0 for x in d),st.median(d))
if __name__=='__main__':
    for file in sys.argv[1:]or['pilot_first_0','extra_transfer_0']:report(file)
