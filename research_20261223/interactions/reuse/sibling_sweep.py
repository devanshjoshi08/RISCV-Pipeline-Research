"""Evaluate immediate sibling controls on a predetermined seed."""
from sibling import *
from sweep import seeded,Random,shift,exhaustive
from collections import Counter
import sys,csv
def panel():
    R=Random(6301991)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('group,A,L,K,bonus,mode,N,states,histories,errors,more_calls,fewer_calls,total_calls,accepted,upper_gap,row_main,row_active,row_extra'.split(','))
    for group,A,L,K,bonus,N,positive in [
        ('exhaustive',2,2,2,0,729,False),
        ('binary',2,3,3,0,192,True),
        ('binary',2,5,3,0,128,True),
        ('ternary',3,4,3,1,48,False),
        ('ternary',3,4,4,0,32,True),
        ('binary',2,6,4,1,48,False)]:
        data=exhaustive() if group=='exhaustive' else seeded(R,A,L,N,positive)
        rows={}
        for ix,(P,Q) in enumerate(data):
            for mode,cap,e,s in run(P,Q,L,K,bonus):
                key=mode if cap is None else f'top{cap}'
                if cap==1:ref=e
                t=rows.setdefault(key,Counter())
                t.update(states=e.stats['paths'],histories=e.stats['wave_histories'],errors=int(e.tv>0),more=int(e.calls>ref.calls),fewer=int(e.calls<ref.calls))
                t.update(calls=e.calls,accepted=e.accepts,gap=e.gap,main=e.main_rows,active=s.active,extra=s.extra)
        for key,t in rows.items():
            out.writerow([group,A,L,K,bonus,key,N,*[t[f] for f in ('states','histories','errors','more','fewer')],*['%.9g'%float(t[f]) for f in ('calls','accepted','gap','main','active','extra')]])
        sys.stdout.flush()
if __name__=='__main__':panel()
