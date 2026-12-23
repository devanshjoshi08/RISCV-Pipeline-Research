"""Match simulator ROI digests, replay invariants and page assignments."""
import csv,statistics as st,json,hashlib
from pathlib import Path
W=Path(__file__).resolve().parent
R=W.parent
def rows(p):
    with p.open()as f:return list(csv.DictReader(f))
def group(label):
    return {(r['case'],int(r['pre']),int(r['post']),int(r['mode'])):r for r in rows(W/(label+'.csv'))}
def equal(r,q):
    for k in ('fetch_fingerprint','roi_directions','cycles','warm_ret','warm_cycles','miss_sha','roi_sha','inst','cond','branches'):
        assert r[k]==q[k],(k,r[k],q[k])
def main():
    g=group('steer')
    def s(pair):return g[('tango',*map(int,pair))]
    equal(s('010'),s('111'));equal(s('110'),s('011'));equal(s('012'),s('112'))
    assert len({r['roi_directions']for r in g.values()})==1
    ref={(r['case'],int(r['id'])//9):r for r in rows(R/'timed/native.csv')}
    cross=group('cross')
    assert len(cross)==len(ref)==10
    equal(cross['tango',0,1,0],s('010'))
    print('workload AA BA AB BB | warm shift held A or B | detailed shift held A or B | natural | shift from nonadditivity')
    good=[]
    for n in dict.fromkeys(k[0]for k in cross):
        A,B=[ref[n,i]for i in [0,1]]
        AA,BB=[int(q['cycles'])for q in (A,B)]
        ag=[cross[n,1,0,0],cross[n,0,1,0]]
        BA,AB=[int(q['cycles'])for q in ag]
        print(n,AA,BA,AB,BB,'|',BA-AA,BB-AB,'|',AB-AA,BB-BA,'|',BB-AA,'|',AA+BB-BA-AB)
        for r,b in zip((A,B),ag):
            # Equality of complete event fingerprints is stronger than elapsed time alone.
            if r['miss_sha']==b['miss_sha']:good.append((n,r['id']))
    print('Identical miss-event digests',len(good),good)
    fixed=group('frames_nat')
    for pre in [0,1]:
        k=('tango',pre,1,0);equal(g[k],fixed[k])
    for tag,pre in [('a',0),('b',1)]:
        data=group('closed_'+tag)
        for k,v in group('fixed_'+tag).items():equal(v,data[k])
        k=('tango',pre,1,0);equal(data[k],fixed[k])
        report=rows(W/('closed_'+tag+'_tango_compare.csv'))
        assert len(report)==4 and all(int(t[v])==0 for t in report for v in ('extra_a','extra_b','different_on_common'))
        a,b=[data['tango',i,1,0]for i in [0,1]]
        print('Fixed',tag,a['cycles'],b['cycles'],'difference',int(b['cycles'])-int(a['cycles']))
if __name__=='__main__':main()
