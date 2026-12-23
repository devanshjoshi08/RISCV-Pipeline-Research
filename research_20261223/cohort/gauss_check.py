"""Summarize Monte Carlo agreement. Paired streams share draft paths."""
from pathlib import Path
import math,csv
D=Path(__file__).resolve().parent
def test(name):
    with (D/name).open()as fp:rows=list(csv.DictReader(fp))
    R={(int(x['case']),int(x['k']),x['mode']):x for x in rows}
    assert len(R)==len(rows)==60
    target={'mean':0,'second':1,'third':0,'fourth':3,'adjacent':0,'negative':.5,'tail':math.erfc(math.sqrt(2))}
    for r in rows:assert sum(int(r[f't{i}']) for i in range(9))==int(r['n'])
    print('Worst absolute ratios of deviation to within-run standard error')
    for m in ['gate','cdf','reject','step']:
        t=[(abs(float(r[k])-v)/float(r[k+'_se']),r['case'],r['k'],k)for r in rows if r['mode']==m for k,v in target.items()]
        print(m,max(t))
    print('scenario K means of accepted counts (gated, CDF, scalar rejection, per-step), max absolute difference across BV length probabilities, max rejection draws')
    for case,k in sorted(set(t[:2]for t in R)):
        a,b,c,d=[R[case,k,m]for m in ['gate','cdf','reject','step']]
        diff=max(abs(int(a[f't{i}'])-int(x[f't{i}']))/int(a['n']) for i in range(k+1) for x in (b,c))
        print(case,k,*[round(float(r['accepted']),4) for r in (a,b,c,d)],round(diff,5),c['maxdraws'])
if __name__=='__main__':test('gauss.csv')
