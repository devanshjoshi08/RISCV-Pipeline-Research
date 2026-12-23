"""Independent byte-for-byte implementation of the pilot 11-line BF16 layout."""
import struct,csv,hashlib,random,operator,sys
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
Q=D.parent/'frontier/quant'
fmt=struct.Struct('<512H')
assert fmt.size==1024
# Rank order as a signed displacement table, including all 22 codes.
alphabet=(0,1,2,-1,3,-2,4,5,6,7,*range(-3,-15,-1))
inverse={v:k for k,v in enumerate(alphabet)}
length=(0,)*3+(2,)*3+(6,)*16
def read_wires():
    rows=list(csv.DictReader((Q/'wire.csv').open()))
    assert len(rows)==192
    bank=[[None]*6 for _ in range(32)]
    for z in rows:
        taps=tuple(int(z[f'src{i}'])-32 for i in range(4))
        assert len(set(taps))==4 and min(taps)>=0 and max(taps)<480
        i,k=int(z['lane']),int(z['tail'])
        assert bank[i][k]is None
        bank[i][k]=taps
    return bank
wire=read_wires()
mask=[tuple(sum(1<<((t+30*(i//32))%480)for t in group)for group in wire[i%32])for i in range(512)]
def pivot(g):
    freq=Counter(g)
    pool=range(max(0,max(g)-7),min(255,min(g)+14)+1)
    return min(pool,key=lambda b:sum(n*length[inverse[v-b]]for v,n in freq.items()),default=255)
def fit(equations):
    # High pivot first, one augmented RHS at bit 0. The C++ implementation
    # chooses low pivots, so the encoded stream need not be byte-identical.
    basis=[0]*481
    for eq in equations:
        while eq>1:
            top=eq.bit_length()-1
            if not basis[top]:
                basis[top]=eq
                break
            eq^=basis[top]
        if eq==1:return None
    solution=1
    for h,row in enumerate(basis):
        if (row&solution).bit_count()%2:solution|=1<<h
    assert not any((q&solution).bit_count()%2 for q in equations)
    return solution>>1
def pack(xs,bits):
    return sum(x<<(bits*i)for i,x in enumerate(xs)).to_bytes(len(xs)*bits//8,'little')
def encode(words,spills):
    e=[(v>>7)&255 for v in words]
    base=bytes((v&127)|((v>>8)&128)for v in words)
    piv=bytes(pivot(e[i:i+128])for i in range(0,512,128))
    reason='range'
    occupied=False
    extra=-1
    if 255 not in piv:
        ranks=[inverse[v-piv[i//128]]for i,v in enumerate(e)]
        equations=[]
        for i,r in enumerate(ranks):
            if r<3:continue
            payload=r-3 if r<6 else 3|((r-6)<<2)
            equations.extend((mask[i][k]<<1)|((payload>>k)&1)for k in range(length[r]))
        extra=len(equations);occupied=extra<=480
        seed=fit(equations)if extra<=488 else None
        reason='capacity' if extra>480 else 'inconsistent'
        if seed is not None:
            packet=base+pack([min(3,r)for r in ranks],2)+piv+seed.to_bytes(60,'little')
            assert len(packet)==704
            return packet,'normal',occupied,extra
    index=len(spills)//384
    assert len(spills)%384==0
    spills.extend(pack([v&63 for v in e],6))
    return base+pack([v>>6 for v in e],2)+struct.pack('<BI59x',255,index),reason,occupied,extra
def decode(packet,spills):
    assert len(packet)==704
    header=packet[640:644]
    fallback=header[0]==255
    if fallback:
        index=struct.unpack_from('<I',packet,641)[0]
        assert 384*(index+1)<=len(spills)
        tail=int.from_bytes(spills[index*384:(index+1)*384],'little')
    else:tail=int.from_bytes(packet[644:],'little')
    words=[]
    for i in range(512):
        sel=(packet[512+i//4]>>(2*(i%4)))&3
        if fallback:
            exp=(sel<<6)|((tail>>(6*i))&63)
        else:
            if sel==3:
                # Do not reuse encoded bit masks in decoding. Read each physical
                # tap explicitly and form all six tail bits in parallel.
                output=0
                for j,taps in enumerate(wire[i%32]):
                    bit=0
                    for t in taps:bit^=(tail>>((t+30*(i//32))%480))&1
                    output|=bit<<j
                s=output&3
                sel=3+s if s<3 else 6+(output>>2)
            exp=header[i//128]+alphabet[sel]
        assert 0<=exp<=255
        words.append(((packet[i]&128)<<8)|(exp<<7)|(packet[i]&127))
    return fmt.pack(*words)
def verify(raw,seed):
    assert len(raw)%1024==0
    stream=bytearray();spills=bytearray();stats=Counter()
    for u in fmt.iter_unpack(raw):
        packet,why,ideal,n=encode(u,spills)
        stream+=packet
        stats[why]+=1
        stats['over_ok']+=why=='normal'and n>480
        stats['ideal']+=ideal
    order=list(range(len(raw)//1024));random.Random(seed).shuffle(order)
    for j in order:
        decoded=decode(stream[j*704:(j+1)*704],spills)
        assert raw[j*1024:(j+1)*1024]==decoded,(j,seed)
    return stats,len(stream),len(spills),hashlib.sha256(stream+spills).hexdigest()
def synthetic():
    # Positive and negative zeros, subnormals, infinities, NaNs, all 65,536 bit patterns.
    raw=struct.pack('<65536H',*range(65536))
    special=[fmt.pack(*([0x7fc1,0xff80,0x0000,0x8000,0x0001,0x7f80,0xffff,0x007f]*64))]
    # Include blocks requiring each long code, including ones straddling segment boundaries.
    for disp in alphabet:
        v=[0x3f80]*512
        for i in (0,31,32,127,128,255,256,383,384,511):v[i]=((127+disp)<<7)|(i&127)
        special.append(fmt.pack(*v))
    rng=random.Random(128)
    raw+=b''.join(special)+rng.randbytes(1024*8)
    return verify(raw,127)
def main():
    print('synthetic',synthetic(),flush=True)
    expected={r['sample']:r for r in csv.DictReader((Q/'direct_trials.csv').open())if r['run']=='mesh26.53761'}
    assert len(expected)==25
    held='held'in sys.argv
    if held:
        expected={r['sample']:r for r in csv.DictReader((Q/'held_direct.csv').open())}
        assert len(expected)==30 and all((r['mode'],r['seed'])==('26','53761')for r in expected.values())
    with (D/('held_check.csv'if held else 'bf16_check.csv')).open('w')as f:
        print('sample,normal,range,capacity,inconsistent,over_ok,ideal,primary_bytes,extra_bytes,payload_sha,raw_sha,matched',file=f)
        for j,r in enumerate(csv.DictReader((Q/('held.csv'if held else 'bf16.csv')).open())):
            name=r['key'];raw=(Q/'cache'/name).read_bytes()
            assert len(raw)==524288 and hashlib.sha256(raw).hexdigest()==r['sha256']
            stats,n,b,h=verify(raw,7+j)
            other=expected[name]
            original=[int(other[k])for k in ('outsider','cap','linear')]
            now=[stats[k]for k in ('range','capacity','inconsistent')]
            match=original==now and round(float(other['packed'])*512)==stats['ideal']
            assert n==512*704 and b==sum(now)*384
            print(name,stats['normal'],*now,stats['over_ok'],stats['ideal'],n,b,h,r['sha256'],match,sep=',',file=f,flush=True)
            print(name,now,original,match,flush=True)
            if 'pilot'in sys.argv and j>=1:break
if __name__=='__main__':main()
