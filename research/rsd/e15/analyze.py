"""Re-check logged before/after windows and produce a paired table."""
import sys,csv
from pathlib import Path
if not __debug__:raise ValueError('Enable assertions')
root=Path(__file__).resolve().parents[1]
directory=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
def read(f):return [l.split() for l in f.read_text().splitlines()]
def events(trace,k):return [row[1:] for row in trace if row[0]==k]
def metric(trace,s):
    value,=[int(line[-1]) for line in trace if ' '.join(line[:-1])==s+':']
    return value

for h,sid,tick,at in [(6,236,1353596,1531667),(10,156,2191208,2449778)]:
    previous=read(root/'experiments'/'E1'/f'sort_{h}_native.txt')
    native=read(directory/f'{h}_passive.txt')
    for m in ('passive','correct','restore'):
        trace=read(directory/f'{h}_{m}.txt')
        override,=events(trace,'OVERRIDE')
        edge,lane,used=map(int,override)
        assert tick-100<=edge<tick and used==int(m=='passive')
        assert events(trace,'CORRECT')==[[str(int(m!='passive'))]]
        fetch=events(trace,'FETCH')
        before=[r for r in fetch if int(r[0])<edge]
        assert before==[r for r in events(native,'FETCH') if int(r[0])<edge] and before
        candidate,=[r for r in fetch if r[:2]==override[:2]]
        origin,=[r for r in events(native,'FETCH') if r[:2]==override[:2]]
        assert candidate[:-1]==origin[:-1] and int(candidate[2],16)==0x1718 and int(candidate[3])==sid
        assert candidate[5]=='1' and int(candidate[6])>=2 and int(candidate[7])==used
        resolve,=[r for r in events(trace,'RESOLVE') if int(r[1],16)==0x1718 and int(r[2])==sid]
        assert int(resolve[3])==used and int(resolve[4])==0
        writes=events(trace,'APPLIED')
        assert [w for w in writes if int(w[0])<edge]==[w for w in events(previous,'APPLIED') if int(w[0])<edge]
        assert len(events(trace,'REQUEST'))<40
        assert len(events(trace,'MARKER'))==48
        assert metric(trace,'Num of committed RISC-V-ops')==5246265
        if m=='passive':
            assert int(resolve[0])==tick
            for k in ('MARKER','REQUEST','APPLIED','Num','Elapsed'):
                assert events(trace,k)==events(previous,k)
        if m=='restore':
            injected,=[w for w in writes if w[3]=='1']
            assert int(injected[1]) in (at,at+1) and injected[2]=='455'
        print(h,m,'prediction at',edge,lane,'resolved',resolve[0],
              'cycles',metric(trace,'Elapsed cycles'),'change',metric(trace,'Elapsed cycles')-metric(native,'Elapsed cycles'),
              'target request at original edge',any(int(r[0])==tick+1 and r[2]=='455' for r in events(trace,'REQUEST')),
              'writes',*(f'{ix}@{c}({n})'+('*' if f=='1' else '') for c,n,ix,f in writes))
