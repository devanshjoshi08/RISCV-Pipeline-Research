"""Offline checks for the archived paired interventions. No trace downloads."""
from pathlib import Path
from collections import Counter
import statistics as st,csv
D=Path(__file__).resolve().parent
def rows(name):
    with (D/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def all_int(r):return {k:int(v) for k,v in r.items()if k!='trace' and not k.endswith('sha')}
def trial(r):
    a=all_int(r)
    assert a['n']==sum(a['n'+str(i)]for i in range(6))
    assert a['diff']==sum(a['d'+str(i)]for i in range(6))
    assert abs(a['base']-a['alter'])<=a['diff']<=a['n']
    assert (a['diff']+a['alter']-a['base'])%2==0
    assert (a['first']<0)==(a['diff']==0)
    return a
def verify():
    traces={}
    for panel,ncases,mode_set,nt in [('pilot',9,{0,3,4,5,6,7},6),('transfer',37,{0,3,4,5},4)]:
        ctl=rows(panel+'_64_0_controls')
        assert len(ctl)==ncases
        target={r['trace']for r in ctl}
        for r in ctl:
            assert r['trace']not in traces
            traces[r['trace']]=r
        trials={}
        for r in rows(panel+'_64_0_tape'):
            a=trial(r);k=(r['trace'],r['position'],r['kind'])
            assert r['trace']in target
            group=trials.setdefault(k,{})
            assert a['mode']not in group
            group[a['mode']]=a
        assert len(trials)==ncases*nt
        for g in trials.values():
            assert set(g)==mode_set and g[0]['fired']==g[3]['fired']
            assert g[0]['base']==g[3]['base'] and g[3]['used']==g[3]['calls']
            assert g[3]['missing']==g[3]['diff']==g[3]['provider_diff']==g[3]['tage_diff']==0
        print(panel,'paired trials',len(trials),'native changes',sum(g[0]['diff']>0 for g in trials.values()),'matched score changes',sum(g[3]['sum_diff'] for g in trials.values()))
    one={}
    for r in rows('one_0'):
        a=trial(r);by=one.setdefault(r['trace'],{})
        assert a['mode']not in by and a['fired']>=a['requested']
        by[a['mode']]=a
    assert len(one)==44
    print('no eligible callback',sorted(set(traces)-set(one)))
    for t,by in one.items():
        assert set(by)=={0,3,4,5,8} and by[0]['base']==by[3]['base']
        assert by[0]['fired']==by[3]['fired'] and not any(a['direct']for a in by.values())
        for mode in (3,4,8):
            assert not any(by[mode][k]for k in ['diff','missing','sum_diff','provider_diff','tage_diff'])
    for m in [0,3,4,5,8]:
        a=[v[m]for v in one.values()];d=[r['base']-r['alter']for r in a]
        print('one',m,'changed',sum(r['diff']>0 for r in a),sum(r['diff'] for r in a),'base',sum(r['base']for r in a),'saved',sum(d),'sum absolute',sum(map(abs,d)),'max',max(map(abs,d)))
    changed={t for t,g in one.items()if len({a['fired']for a in g.values()})>1}
    common={}
    for r in rows('common'):
        a=trial(r);common.setdefault(r['trace'],{})[a['mode']]=a
    assert set(common)==changed
    for t,g in common.items():
        assert len(g)==5 and len({a['fired']for a in g.values()})==1
        assert next(iter(g.values()))['fired']>=max(a['fired']for a in one[t].values())
    for m in [0,3,4,5,8]:
        g=[common.get(t,r)[m]for t,r in one.items()]
        print('common-trigger panel',m,sum(a['diff']>0 for a in g),sum(a['diff']for a in g),'direct',sum(a['direct']for a in g),'missing',sum(a['missing']for a in g))
    draw=rows('draw_0')
    assert len(draw)==len(one)and {r['trace']for r in draw}==set(one)
    for r in draw:
        a=all_int(r)
        assert a['fired']==one[r['trace']][0]['fired']and a['same_key']==a['same_seed']==a['changed_history']==1
        assert a['next_seed0']!=a['next_seed1'] and (a['pt0'],a['phist0'])!=(a['pt1'],a['phist1'])
        assert bool((a['next_seed0']^a['next_seed1'])&127)==bool(a['changed_value'])
    print('first raw mismatch verified for',len(draw),'low seven changed',sum(int(r['changed_value'])for r in draw),'phase,site',dict(Counter((r['phase'],r['site'])for r in draw)))
    reverse=rows('reverse')
    assert len(reverse)==len(one) and {r['trace']for r in reverse}==set(one)
    for r in reverse:
        a=trial(r);y=one[r['trace']][0]
        assert a['trigger']==y['fired']and a['base']==y['alter']
        assert a['missing']==a['diff']==a['provider_diff']==a['sum_diff']==a['tage_diff']==0
    print('reverse controls',len(reverse),'changed draws',sum(int(r['changed_draws'])for r in reverse))
if __name__=='__main__':verify()
