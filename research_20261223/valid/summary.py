"""Reconcile the bounded Berti results with the untouched controls."""
from pathlib import Path
import csv,statistics as st,sys
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V.parent/'timed'))
from report import pair,panel
def source(path):return list(csv.DictReader(path.open()))
def gain(row,suffix=''):
    return 100*(int(row[suffix+'instructions'])*int(row['reference_cycles'])/(int(row[suffix+'cycles'])*int(row['reference_instructions']))-1)
def check():
    for u in source(V/'shift.csv'):
        if u['mode']=='stock_diag':
            v=next(v for v in source(V.parent/'warm/steer.csv')if (v['pre'],v['post'],v['mode'])==(u['pre'],u['post'],'0'))
            assert u['roi_sha']==v['roi_sha']and u['events_sha']==v['miss_sha']
            assert u['diagnostic']=='237@64;256@-1'
        else:assert not u['diagnostic'] and int(u['cycles'])==1870985
    g=source(V/'graphs.csv')
    assert len(g)==74 and all(len(r['trace_sha'])==64 and r['exe_sha']==g[0]['exe_sha']for r in g)
    print('Panel, change in prefetch IPC %, pref speedup raw/byte %, diff pp, old diff, change in diff')
    diffs={'graph':[],'pilot':[]}
    for n in dict.fromkeys(r['case']for r in g):
        x={r['mode']:r for r in g if r['case']==n}
        if 'identity'in x:assert x['identity']['roi_sha']==x['raw']['roi_sha']
        a,b=x['raw'],x['byte']
        ipc=lambda t:int(t['instructions'])/int(t['cycles'])
        diff=gain(b)-gain(a);old=gain(b,'old_')-gain(a,'old_')
        print(n,*[round(v,4)for v in [100*(ipc(b)/ipc(a)-1),gain(a),gain(b),diff,old,diff-old]])
        diffs[a['source']].append(diff)
    for k,l in diffs.items():
        print(k,len(l),'over 1pp',sum(x>1 for x in l),'under -1pp',sum(x< -1 for x in l),'range',min(l),max(l))
    d=source(V/'resolve.csv')
    assert len(d)==28
    print('Timing arm, PRF, early flag, Δ cycles nopref and prefetch, raw speedup, byte speedup, difference, Δ blocked pre-transfer and post-transfer cycles')
    for a,b in zip(d[::2],d[1::2]):
        assert a['mode']=='raw' and b['mode']=='byte'
        if a['set']=='triangle'and a['prf']=='288'and a['early']=='0':
            for r in (a,b):assert r['roi_sha']==next(t for t in g if t['trace_sha']==r['trace_sha'])['roi_sha']
        delta=lambda k:int(b[k])-int(a[k])
        def rate(r):return 100*(int(r['instructions'])*int(r['reference_cycles'])/(int(r['cycles'])*int(r['reference_inst']))-1)
        print(a['set'],a['prf'],a['early'],delta('reference_cycles'),delta('cycles'),*[round(z,3)for z in (rate(a),rate(b),rate(b)-rate(a))],delta('pretransfer'),delta('posttransfer'))
def branch(more):
    for name in ('native','feedback'):
        t=panel('bounded_'+name)
        pair(name,t[(20,0)],t[(20,9)],True)
    r=t[(20,0)]
    if more:
        b=panel('bounded_bank')
        pair('bank',r,b[(19,0)])
        pair('paid',r,b[(19,9)],True)
        pair('within19',b[(19,0)],b[(19,9)])
        v=panel('bounded_control')
        pair('pc',r,v[(20,19)])
        pair('same',r,v[(20,20)])
        pair('vs_pc',v[(20,19)],t[(20,9)],True)
if __name__=='__main__':
    check()
    branch('all'in sys.argv)
