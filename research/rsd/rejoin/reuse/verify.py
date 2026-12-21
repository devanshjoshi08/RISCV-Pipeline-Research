"""Check the completed observer smoke capture only. No new simulation or efficacy test."""
from pathlib import Path
import lzma,hashlib,tarfile,csv,struct,sys
here=Path(__file__).resolve().parent
root=here.parents[1]
assert __debug__
with tarfile.open(root/'horizon/load/captures.tar.xz') as tf:
    saved=tf.extractfile('edn.log').read().decode().splitlines()
misses=[tuple(map(int,line.split()[1:])) for line in saved if line.startswith('MISS ')]
observed=(here/'edn.log').read_text().splitlines()
assert [r for r in saved if not r.startswith('MISS ')]==[r for r in observed if not r.startswith('JOIN ')]
counts=next(r.split()[1:] for r in observed if r.startswith('JOIN '))
assert list(map(int,counts))[3:7]==[198,0,2198,2198]
b=lzma.decompress((here/'edn.bin.xz').read_bytes())
assert hashlib.sha256(b).hexdigest()==(here/'edn.sha256').read_text().split()[0]
if len(sys.argv)==2:
    e=Path(sys.argv[1]).read_bytes()
    expected=next(csv.DictReader((root/'tc/second/inputs/manifest.csv').open()))
    assert hashlib.sha256(e).hexdigest()==expected['trace_sha256']
else:
    assert len(sys.argv)==1
    e=None
offset=0;cuts=[];retired=seen=0
while offset<len(b):
    row=struct.unpack_from('<18I',b,offset)
    offset+=72
    pc,w,rd=row[:3];birth,ex,wb=row[7:10];ret,cut,n=row[15:]
    assert birth and birth<=ret and n<64
    if e:
        p,i,npc,d,val,flags=struct.unpack_from('<6I',e,retired*24)
        assert (pc,w,rd)==(p,i,d) and (not d or row[13]==val)
    if cut:
        cuts.append((retired,pc,ret))
        assert (w&127)==99 and ex+1==cut<=ret
    else:assert n==0
    for _ in range(n):
        dead=struct.unpack_from('<15I',b,offset)
        offset+=60;seen+=1
        assert dead[7]<cut and dead[7]>=birth and dead[9]<=cut
    retired+=1
assert offset==len(b) and cuts==misses and seen==2198 and retired==250564
print('EDN observer verified',retired,'retirements',len(cuts),'direction redirects',seen,'younger entries. Full trace checked?',e is not None)
