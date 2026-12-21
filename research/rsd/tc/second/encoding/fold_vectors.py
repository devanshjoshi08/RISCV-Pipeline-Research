"""Check coefficient wiring independently via column accumulation and full TAGE keys."""
from pathlib import Path
import json
columns=json.loads((Path(__file__).resolve().parents[1]/'fold/columns.json').read_text())
def fold(h,coeff):
    z=0
    for j in range(24,64):
        if h>>j&1: z^=coeff[j-24]
    return (h&0xffffff)|(z<<24)
def hash_bank(pc,h,length):
    row=((pc&255)^(pc>>8)^(pc>>16))&255
    tag=pc&511
    for j in range(length):
        row^=((h>>j)&1)<<(j%8)
        tag^=(((h>>j)^(h>>((j+1)%length)))&1)<<(j%9)
    return tag<<8|row
def keys(pc,h,coeff):
    return sum(hash_bank(pc,fold(h,coeff) if n==32 and coeff else h,n)<<(17*i)
               for i,n in enumerate([4,8,16,32,64]))
def vector(h,s,pc,wpc,ctl,q):
    write=s
    if ctl&10==10 and (ctl>>17&7)>(ctl>>11&7):
        write=((s<<1)|(ctl>>2&1))&((1<<64)-1)
    record=[h,s,pc,wpc,ctl,q]
    for name in ('stride','code','shuffled'):
        coeff=columns[name]
        record.extend([keys(pc,q,coeff),keys(wpc,write,coeff)])
    print(*(f'{x:x}' for x in record))
for i in range(64):
    vector(1<<i,1<<i,0,0,0,1<<i)
for i,line in enumerate(Path('vectors.txt').read_text().splitlines()):
    if i%8: continue
    h,s,_,_,pc,wpc,ctl,q,rk,wk,*rest=map(lambda x:int(x,16),line.split())
    assert keys(pc,q,None)==rk
    vector(h,s,pc,wpc,ctl,q)
