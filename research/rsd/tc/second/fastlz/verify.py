"""Reconcile scoped runs, two exact endpoints and count all address-gated changes."""
from pathlib import Path
import csv,sys,tarfile
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'quant'))
from analyze import s,pack,unpack,decode,correlate
from score import parse
if sys.argv[1:]:
    pack.programs=['probe']
    pack.archive(Path(sys.argv[1]),Path(sys.argv[2]),list(map(str,range(8))))
    sys.exit()
def control(file,mode):
    with tarfile.open(here.parent/'blind'/(file+'.tar.xz'),'r:xz') as t:
        buf=t.extractfile('fastlz_'+mode+'.log').read()
        if file=='guard':return parse(buf,mode)[0]
        return decode(buf,mode)
a=control('guard','both')
b=control('qloop','literalL')
rows=[]
streams={}
for (_,idx),text in unpack(here/'events.tar.xz',['probe'],list(map(str,range(8)))):
    mask=int(idx)
    lines=text.splitlines(keepends=True)
    assert f'SCOPE {idx}\n'.encode() in lines
    body=b''.join(l for l in lines if not l.startswith((b'GROUP ',b'SCOPE ')))
    clean=decode(body,'literalL')
    streams[mask]=clean
    obs,_,sites=correlate(a,clean)
    old=correlate(a,a)[2]
    assert {pc:t[:2] for pc,t in sites.items()}=={pc:t[:2] for pc,t in old.items()}
    stats={}
    for l in lines:
        if l.startswith(b'GROUP '):
            i,n,p,c,m,q,d=map(int,l.split()[1:])
            assert i not in stats and n>=p>=0 and m>=q>=0
            assert (c,d)==((p,q) if (mask>>i)&1 else (0,0))
            stats[i]=(n,p,c,m,q,d)
    assert set(stats)=={0,1,2}
    for j,(n,p,c,m,q,d) in sorted(stats.items()):
        rows.append(dict(mask=mask,group=j,lookups=n,potential=p,changes=c,updates=m,eligible=q,changed=d,
                         cycles=obs['cycles'],errors=obs['errors'],at6492=sites[6492][2]))
assert streams[0]==a and streams[7]==b
assert all(streams[m] == (b if m & 2 else a) for m in range(8))
assert all(r["potential"] == r["eligible"] == 0 for r in rows if r["group"] == 0)
w=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
w.writeheader()
w.writerows(rows)
