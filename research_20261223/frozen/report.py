from pathlib import Path
import csv
F=Path(__file__).resolve().parent
def rows(code):
    return list(csv.DictReader((F/(code+'.csv')).open()))
def run():
    t=rows('test');z=rows('edge')
    print('case cfg offered gains/losses, Δ cycles from fixes only, harm only, both, interaction, full, max fallback')
    for case,cfg in dict.fromkeys((r['case'],r['cfg'])for r in t):
        g={r['code']:r for r in t if (r['case'],r['cfg'])==(case,cfg)}
        assert len(g)==(4 if cfg.endswith('.nopref')else 5)
        def d(k,field='cycles'):return int(g[k][field])-int(g['base'][field])
        fix,harm,both=[d(k)for k in ('fix','harm','both')]
        for i,r in g.items():
            if i=='original':continue
            assert all(r[key]==g['base'][key]for key in ['corrections','damage'])
        print(case,cfg.split('.')[-1],g['base']['corrections'],g['base']['damage'],fix,harm,both,both-fix-harm,d('original')if 'original'in g else '-',max(int(r['end_fallback'])for r in g.values()))
    print('case cfg boundary (0=warmup) step, Δ cycles, Δ conditional stalls, Δ other stalls')
    for a,b in zip(z,z[1:]):
        if a['cfg']!=b['cfg']:continue
        def delta(key):return int(b[key])-int(a[key])
        assert int(b['k'])==int(a['k'])+1
        assert int(b['tail'])==int(a['tail'])==0
        print(a['case'],a['cfg'].split('.')[-1],b['id'],b['kind'],delta('cycles'),delta('cond_block'),delta('block')-delta('cond_block'))
if __name__=='__main__':run()
