"""Small, revision-specific STF probe. Only decoded metadata is retained."""
if not __debug__:
    raise RuntimeError("Assertions must be enabled")
import collections, hashlib, struct, subprocess, urllib.request
URL = "https://raw.githubusercontent.com/riscv-software-src/riscv-perf-model/6eb633dca8bb7d87a7aba4b7e629a0ad8e903584/traces/core_riscv.zstf"
def fetch(lo,hi):
    r = urllib.request.Request(URL,headers={"Range":f"bytes={lo}-{hi}"})
    with urllib.request.urlopen(r,timeout=20) as f:
        assert f.status == 206 and f.headers["Content-Range"] == f"bytes {lo}-{hi}/662369"
        b = f.read()
    assert len(b)==hi-lo+1
    return b
tail = fetch(661497,662368)
idx = list(struct.iter_unpack('<QQQ',tail[8:]))
assert hashlib.sha256(tail).hexdigest()=="6bec949961198862ab6cc1703ce156ab39797f1be47ab333310009901a8d8799"
assert len(idx)==36==int.from_bytes(tail[:8],'little')
raw = fetch(0,idx[10][0]-1)
assert hashlib.sha256(raw).hexdigest()=="a3979db9fb2ec5b1f934f705c0a6d293177adf371ec4ff43c42fc4177ce0b4db"
assert struct.unpack('<4sQQ',raw[:20]) == (b'ZSTF',100000,661497)
print('prefix bytes, sha256',len(raw),hashlib.sha256(raw).hexdigest())
print('index bytes, sha256',len(tail),hashlib.sha256(tail).hexdigest())
header = bytes.fromhex('01535446020100000005000000040100050200060c010100120054726163652066726f6d2044726f6d616a6f07210008000000000009aa0201000000000013')
pc = struct.unpack_from('<Q',header,len(header)-9)[0]
def target(x,k):
    if k==4:
        u = ((x>>31)<<12)|(((x>>7)&1)<<11)|(((x>>25)&63)<<5)|(((x>>8)&15)<<1)
        return pc+(u^4096)-4096
    u = ((x>>12&1)<<8)|((x>>10&3)<<3)|((x>>5&3)<<6)|((x>>3&3)<<1)|((x>>2&1)<<5)
    return pc+(u^256)-256
c=collections.Counter()
pcs=set()
addrs=set()
branches=hashlib.sha256()
n=0
for j in range(10):
    b = subprocess.run(['zstd','-dcq'],input=raw[idx[j][0]:idx[j+1][0]],capture_output=True,check=True).stdout
    assert len(b)==idx[j][2]
    if j==0: assert b.startswith(header)
    else: assert pc == idx[j][1],(pc,idx[j])
    i=len(header) if j==0 else 0
    t=None
    while i<len(b):
        d=b[i]
        i+=1
        if d==31:
            assert t is None
            t=struct.unpack_from('<Q',b,i)[0]
            i+=8
        elif d==60:
            a,size,flags,rw=struct.unpack_from('<QHHB',b,i)
            i+=13
            assert flags==0 and rw in (1,2) and b[i]==61 and size in (8,16,32,64),(size,flags,rw,b[i:i+20].hex())
            c['load' if rw==1 else 'store']+=1
            addrs.add(a)
            i+=9
        elif d in (240,241):
            k=4 if d==240 else 2
            x=int.from_bytes(b[i:i+k],'little')
            i+=k
            n+=1
            assert (x&3==3)==(k==4)
            if (k==4 and x&127==99) or (k==2 and x&3==1 and x>>13 in (6,7)):
                dest=target(x,k)
                assert t is None or t==dest,(n,hex(x),pc,t,dest)
                c['conditional']+=1
                c['taken']+=int(t is not None)
                c['fallthrough_target']+=int(dest==pc+k)
                pcs.add(pc)
                branches.update(struct.pack('<IQQB',n,pc,dest,int(t is not None)))
            pc=t if t is not None else pc+k
            t=None
        else: raise ValueError((n,i,d,b[i-10:i+24].hex()))
    assert i==len(b) and t is None and n==100000*(j+1) and pc==idx[j+1][1],(j,n,pc,idx[j+1])
print('instructions',n,'unique conditional PCs',len(pcs),'unique memory start addresses',len(addrs))
print(dict(c))
print('conditional stream sha256',branches.hexdigest())
