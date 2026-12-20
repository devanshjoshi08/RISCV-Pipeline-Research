"""Decode the selected x86 input windows and emit only PC, ordinal, direction."""
import csv,hashlib,lzma,sys
from pathlib import Path
import numpy as np
if not __debug__:raise RuntimeError('checks required')
folder=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir()
def hashdata(data):return hashlib.sha256(data).hexdigest()
with (folder/'sources.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==len(set(r['program'] for r in rows))==20
def decode(row):
    name=row['program']
    compressed=(folder/(name+'.xz')).read_bytes()
    assert hashdata(compressed)==row['sha256']
    data=lzma.LZMADecompressor().decompress(compressed,max_length=3000000*64)
    assert len(data)==3000000*64
    r=np.frombuffer(data,dtype='u1').reshape((-1,64))
    assert r[:,8].max()<=1 and r[:,9].max()<=1
    candidate=np.flatnonzero((r[:,10]==26)|(r[:,11]==26))
    s=r[candidate,12:16]; d=r[candidate,10:12]
    reads_ip=(s==26).any(1)
    sp=(s==6).any(1)|(d==6).any(1)
    flag_or_other=((s!=0)&(s!=26)&(s!=6)).any(1)
    select=candidate[reads_ip&~sp&flag_or_other]
    assert (r[select,8]==1).all()
    br=np.zeros(len(select),dtype=[('pc','<u4'),('i','<u4'),('dir','u1')])
    ip=np.frombuffer(data,dtype='<u8')[::8][select]
    br['pc']=(ip<<2)&0xffffffff
    br['i']=select+1
    br['dir']=r[select,9]
    n=len(np.unique(ip));lost=n-len(np.unique(br['pc']))
    assert br.itemsize==9
    payload=br.tobytes()
    (out/(name+'.br')).write_bytes(payload)
    print(name,len(ip),lost,flush=True)
    return name,len(ip),int((select<500000).sum()),n,lost,hashdata(data),hashdata(payload)
with (out/'manifest.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('program conditionals warmup sites collisions raw_sha256 br_sha256'.split())
    for row in rows:w.writerow(decode(row))
