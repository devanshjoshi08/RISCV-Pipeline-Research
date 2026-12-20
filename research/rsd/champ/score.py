import csv
from pathlib import Path
here=Path(__file__).resolve().parent
def read(f):
    with (here/f).open() as d:return list(csv.DictReader(d))
m={r['program']:r for r in read('manifest.csv')}
s={r['program']:r for r in read('sources.csv')}
assert len(s)==20 and m.keys()==s.keys()
rows=read('results.csv')
data={(r['program'],int(r['mode']),int(r['delay'])):r for r in rows}
assert len(data)==len(rows)==120
for name,r in m.items():
    assert int(r['collisions'])==0
    for mode in (0,1,3):
        for d in (0,16):
            assert int(data[name,mode,d]['n'])==int(r['conditionals'])-int(r['warmup'])
for d in (0,16):
    base=sum(int(data[n,0,d]['misses']) for n in m)
    for mode in (1,3):
        diff={n:int(data[n,mode,d]['misses'])-int(data[n,0,d]['misses']) for n in m}
        q=list(diff.values())
        print('delay',d,'mode',mode,'errors',base,base+sum(q),'delta',sum(q),'MPKI change',sum(q)/50000,'relative change',f'{sum(q)/base:+.4%}')
        print('wins',sum(x<0 for x in q),'ties',q.count(0),'losses',sum(x>0 for x in q),'excl. largest win',sum(q)-min(q))
        for n,v in diff.items():print(n,v)
