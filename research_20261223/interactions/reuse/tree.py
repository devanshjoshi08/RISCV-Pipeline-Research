"""Counterfactual sibling row costs under an exact tree bonus comparator."""
from sibling import *
from sweep import shift,Random,seeded
import sys,csv
from collections import Counter
def emit():
    wr=csv.writer(sys.stdout,lineterminator='\n')
    wr.writerow('group,A,L,K,N,tree,cap,calls,states,histories,tv_errors,regress,victory,main_rows,tree_rows,bonus_tokens,mixture_taps'.split(','))
    R=Random(88513)
    for A,L,K,N,positive in [(2,6,6,1,True),(3,4,4,1,True),(2,6,4,64,False),(3,4,3,64,True),(3,5,4,12,False)]:
        data=[shift(A,L,F(1,1000))] if N==1 else seeded(R,A,L,N,positive)
        group='shift' if N==1 else 'random'
        S={}
        methods=[(0,1),(A,1),(A,A)] if A==2 else [(0,1),(2,1),(2,2),(A,1),(A,A)]
        for P,Q in data:
            for tree,cap in methods:
                lab=Siblings(cap=cap)
                e=Enumeration(P,Q,L,K,True,labeler=lab,tree_cap=tree).run()
                if cap==1:ref=e.calls
                t=S.setdefault((tree,cap),Counter())
                t.update(calls=e.calls,states=e.stats['paths'],hist=e.stats['wave_histories'],errors=int(e.tv>0),regress=int(e.calls>ref),victory=int(e.calls<ref),main=e.main_rows,tree=e.tree_extra,bonus=e.tree_bonus,extra=lab.extra)
        for (tree,cap),t in S.items():
            wr.writerow([group,A,L,K,N,tree,cap,'%.10g'%t['calls'],*[t[f] for f in ('states','hist','errors','regress','victory')],*['%.10g'%float(t[f]) for f in ('main','tree','bonus','extra')]])
        sys.stdout.flush()
if __name__=='__main__':emit()
