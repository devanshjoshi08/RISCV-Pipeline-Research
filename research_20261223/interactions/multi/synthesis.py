"""Reconcile held-out value tests, selective replay and legal-encoding controls."""
from pathlib import Path
import csv, statistics as st
here=Path(__file__).resolve().parent
def read(name):
    with (here/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def sem():
    for phase in ('1','2'):
        rows=read('semantic_'+phase)
        times=read('restricted_'+phase)
        for mode in (134,262,70):
            select=lambda r:mode==70 or r['candidates' if mode==134 else 'strict']=='1'
            keep=[r for r in rows if select(r)]
            print('semantic',phase,mode,len(keep),len(set(r['pc'] for r in keep)),*(sum(int(r[k]) for r in keep) for k in ['test','missing','errors','roi','roi_errors']))
            for row in times:
                if row['mode']!=str(mode):continue
                exp=sum(int(r['roi']) for r in keep if r['name']==row['name'])
                assert exp==int(row['aliased']),(row['name'],mode,exp,row['aliased'])
def timing():
    rows=read('native_time')
    for first in ('inplace','fresh',''):
        s=[float(r['fresh_ns'])/float(r['inplace_ns']) for r in rows if not first or r['first']==first]
        print('paired fresh/inplace',first or 'all',len(s),sum(x<1 for x in s),st.quantiles(s,n=4,method='inclusive'))
    rows=read('native_replay')
    for crack in ('1','2'):
        ys=[r for r in rows if r['crack']==crack]
        assert len(ys)==4 and len(set(r['raw'] for r in ys))>=2
        assert len(set(r['norm'] for r in ys[1:]))==1
        assert (ys[0]['norm']==ys[1]['norm'])==(crack=='1')
        print('replay',crack,*[r['roi_cycles'] for r in ys],100*(int(ys[1]['roi_cycles'])/int(ys[0]['roi_cycles'])-1))
if __name__=='__main__':
    sem();timing()
