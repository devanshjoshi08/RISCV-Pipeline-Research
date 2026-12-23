"""Pair fixed ordinal prediction measurements with the simulator's own ROI."""
from pathlib import Path
import csv, math, statistics as st,sys
T=Path(__file__).resolve().parent
def panel(tag,n=5):
    rows=list(csv.DictReader((T/(tag+'.csv')).open()))
    by={}
    for r in rows:
        t=(int(r['banks']),int(r['id']))
        item=by.setdefault(t,{})
        assert r['case'] not in item
        item[r['case']]=r
    assert len(by) and all(len(item)==n for item in by.values()),(tag,[len(item)for item in by.values()])
    return by
def pair(text,a,b,detail=False):
    assert set(a)==set(b)
    saved=[];changes=[];values=[];tot=0
    def num(r,k):return int(r[k])
    for case,r in a.items():
        q=b[case]
        for k in ('cfg','mode','seed','slots','delay','fixed','branches','trace_sha'):
            assert r[k]==q[k],(case,k,r[k],q[k])
        if gain_warm:=num(q,'warm')-num(r,'warm'):
            print('phase boundary',case,'change in warm fetched',gain_warm,'change in warm conditional overlap',num(q,'warm_tail')-num(r,'warm_tail'))
        if r['banks']==q['banks'] and not text.startswith('ports'):assert q['exe_sha']==r['exe_sha']
        def gain(k):return num(r,k)-num(q,k)
        mult=num(q,'instructions')*num(r,'cycles')/(num(r,'instructions')*num(q,'cycles'))
        saved.append(gain('issued')); tot+=num(r,'issued')
        changes.append(mult)
        values.append([case,gain('errors'),gain('issued'),gain('dir_done'),gain('target_done'),gain('dir_span'),gain('target_span'),gain('cycles'),gain('llcmiss'),round(100*(mult-1),4)])
    pct=lambda v:round(100*(st.geometric_mean(v)-1),4)
    without=[pct(changes[:i]+changes[i+1:])for i in range(len(changes))if len(changes)>1]
    print(text,'issued',sum(saved),'of',tot,'wins',sum(z>0 for z in saved),'speedup',pct(changes),'wins',sum(z>1 for z in changes),'drop1',min(without,default='-'),max(without,default='-'))
    if detail:
        print('case saved_dir_errors saved_issued saved_direction_done saved_target_done direction_span target_span cycles LLCmiss speedup%')
        for v in values:print(*v)
def main(args):
    base=panel('feedback');r=base[(20,0)]
    pair('key3',r,base[(20,9)],True)
    if 'bank'in args:
        bank=panel('bank')
        pair('bank',r,bank[(19,0)])
        pair('paid',r,bank[(19,9)],True)
        pair('within19',bank[(19,0)],bank[(19,9)])
    if 'control'in args:
        c=panel('control')
        pair('pc',r,c[(20,19)])
        pair('same',r,c[(20,20)])
        pair('vs_pc',c[(20,19)],base[(20,9)],True)
    if 'native'in args:
        n=panel('native')
        pair('native',n[(20,0)],n[(20,9)],True)
    if 'ippanel'in args:
        n=panel('ippanel')
        pair('ippanel',n[(20,0)],n[(20,9)],True)
if __name__=='__main__':main(sys.argv[1:])
