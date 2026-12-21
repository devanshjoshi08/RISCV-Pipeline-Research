"""Lossless difference between passive captures. Keep every loop selection mark."""
from pathlib import Path
import struct,lzma,hashlib,re,sys
from readlogs import names,here
def encode(raw,second):
    head=hashlib.sha256(second).digest()
    records=bytearray()
    for m in re.finditer(rb'^Y ([0-9a-f]{8})\n',second,re.M):
        records.extend(struct.pack('<II',m.start(),int(m[1],16)))
    blob=head+lzma.compress(records,preset=2)
    assert decode(raw,blob)==second
    return blob
def decode(raw,blob):
    start=0
    out=bytearray()
    for pos,tick in struct.iter_unpack('<II',lzma.decompress(blob[32:])):
        end=start+pos-len(out)
        assert start<=end<=len(raw)
        out.extend(raw[start:end])
        out.extend(b'Y %08x\n'%tick)
        start=end
    out.extend(raw[start:])
    assert hashlib.sha256(out).digest()==blob[:32]
    return bytes(out)
if __name__=='__main__':
    src,again,dest=map(Path,sys.argv[1:4])
    dest.mkdir(exist_ok=True)
    for name in sys.argv[4:] or names():
        raw=(src/name).read_bytes()
        sec=(again/name).read_bytes()
        assert raw.count(b'OBS cycles=')==sec.count(b'OBS cycles=')==1
        difference=encode(raw,sec)
        with (dest/(name+'.xz')).open('xb') as dst:dst.write(difference)
        print(name,sec.count(b'\nY '),len(difference),flush=True)
