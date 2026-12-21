"""Lossless compression, L service timestamps stored as deltas and lookup age."""
import sys,lzma,hashlib,io,array,json,csv
from pathlib import Path
here=Path(__file__).resolve().parent
def names():
    data=list(csv.DictReader((here.parent/'cross/apps/manifest.csv').open()))
    modes=json.loads((here/'modes.json').read_text())
    return [r['program']+'_'+m+'.log' for r in data for m in modes]
def encode(raw):
    dates=array.array('I')
    ages=array.array('I')
    out=io.BytesIO()
    prev=0
    for line in io.BytesIO(raw):
        if line[:2]==b'L ':
            tick=int(line[2:10],16)
            dates.append(tick-prev)
            ages.append(tick-int(line[11:19],16))
            prev=tick
            out.write(b'L'+line[19:])
        else:out.write(line)
    for a in (dates,ages):
        assert a.itemsize==4
        if sys.byteorder=='big':a.byteswap()
    data=len(dates).to_bytes(4,'little')+dates.tobytes()+ages.tobytes()+out.getvalue()
    return hashlib.sha256(raw).digest()+lzma.compress(data,preset=2)
def decode(block):
    data=lzma.decompress(block[32:])
    n=int.from_bytes(data[:4],'little')
    dates=array.array('I',data[4:4+n*4]);ages=array.array('I',data[4+n*4:4+n*8])
    if sys.byteorder=='big':dates.byteswap();ages.byteswap()
    tick=i=0
    out=io.BytesIO()
    for line in io.BytesIO(data[4+8*n:]):
        if line[:2]==b'L ':
            tick+=dates[i]
            out.write(b'L %08x %08x'%(tick,tick-ages[i])+line[1:])
            i+=1
        else:out.write(line)
    raw=out.getvalue()
    assert i==n and hashlib.sha256(raw).digest()==block[:32]
    return raw
def logs(directory=here/'logs'):
    assert sorted(p.name for p in directory.glob('*.xz'))==sorted(name+'.xz' for name in names())
    for name in names():yield name,decode((directory/(name+'.xz')).read_bytes())
def pack(job):
    src,dest,name=job
    data=(src/name).read_bytes()
    assert data.count(b' done=1\n')==data.count(b'OBS cycles=')==1
    out=encode(data)
    assert decode(out)==data
    with (dest/(name+'.xz')).open('xb') as f:f.write(out)
    return name,len(out)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    src,dest=map(Path,sys.argv[1:3])
    dest.mkdir(exist_ok=True)
    cases=sys.argv[3:] or names()
    with ThreadPoolExecutor(2) as jobs:
        for n,z in jobs.map(pack,[(src,dest,k) for k in cases]):print(n,z,flush=True)
