"""Check the archived controlled runs without importing the builder or its interpreter."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import re
import sys
import tarfile
from pathlib import Path
from histories import decode, lookup_delta, events

if not __debug__:
    raise RuntimeError('checks must be enabled')
base = Path(__file__).resolve().parent.parent/'in_core'
cases = [(p,119) for p in (1,2,3,4,5,6,12)] + [(1,93),(1,156),(1,157),(2,239),(4,19)]
expected = {f'p{p:02d}n{n:03d}': (p,n) for p,n in cases}
modes = ('ct30','ct31','ct38','ct39','cl30')


def image(p,n,bad=0):
    """Independent encoding template for the constants and fixed addresses."""
    assert (n+1)%p==0
    seq = ([1]+[0]*(p-1))*((n+1)//p)
    seq[-1] = 1-seq[-1]
    seq = seq*48
    count = len(seq)
    nt = 48 if p==1 else count-count//p-48
    assert nt==seq.count(0)
    hi = (count+2048)//4096
    # The conditional branch at 0x103c skips the one-instruction accumulator.
    ops = [0x008000ef,0x0000006f,0x00000413|(bad<<20),0x000004b7|(hi<<12),
           0x00048493|((count%4096)<<20),0x00000913,0x00000993,0x00000a17,
           0x010a0a13,0x0080006f,0x04c0006f,0x00193293,0x0009c313|(n<<20),
           0x00133313,0x0062c2b3,0x00029463,0x00140413,0x00190913,
           0x00093393|(p<<20),0x407003b3,0x00797933,0x00198993,0xfff30313,
           0x0069f9b3,0xfff48493,0x0014be13,0x002e1e13,0x41ca0e33,0x000e0067]
    if nt<=2047:
        ops += [0x00000513|(nt<<20)]
    else:
        assert nt%4096
        ops += [0x00000537|(((nt+2048)//4096)<<12),0x00050513|((nt%4096)<<20)]
    ops += [0x00854533,0x00153513,0x40a00533,0x600d02b7,0x00128293,0x00557533,0x00008067]
    rom = (bytes(4096)+b''.join(op.to_bytes(4,'little') for op in ops)).ljust(65536,b'\0')
    payload = ''.join(rom[i:i+16][::-1].hex()+'\n' for i in range(0,65536,16)).encode()
    regs = [0]*32
    regs[1],regs[5],regs[8],regs[10] = 0x1004,0x600d0001,nt+bad,0 if bad else 0x600d0001
    regs[20],regs[28] = 0x102c,0x1028
    return seq, 17*count+nt+19+int(nt>2047), regs+[0x1004]+[0]*32, payload


def ideal(x):
    """P12 encoding directly from the last 157 retired conditionals."""
    diff = ((x ^ (x<<12)) & ((1<<157)-1)) >> 12
    span = 157 if diff==0 else 11+(diff&-diff).bit_length()
    raw = x&((1<<30)-1)
    if span<22:
        return raw
    if span<30:
        return (raw&((1<<29)-1)) | ((1-((x>>5)&1))<<29)
    return raw ^ ((157-span)<<22)


def witness(data,p,n):
    event=list(events(data))
    if (p,n)==(1,157):
        print('P1 n157 episode 2')
        for i in (158,313,314,315):
            _,h,_,y=event[i]
            want=ideal(int(''.join(str(v[3]) for v in event[i-157:i]),2))
            print('i=%d j=%d actual=%#x retired=%#x y=%d'%(i,i-158,h,want,y))
        assert event[314][1]==event[315][1] and event[314][3]!=event[315][3]
    if (p,n)==(12,119):
        misses=Counter(i%120 for i,(_,_,a,y) in enumerate(event) if a!=y)
        print('P12 n119 errors by offset',sorted(misses.items()))
        conflicts=Counter()
        shared=Counter()
        for q in range(48):
            rows=defaultdict(list)
            keys=defaultdict(list)
            for j,(_,h,a,y) in enumerate(event[120*q:120*(q+1)]):
                f=lookup_delta(h)
                row=(f^(f>>6)^(f>>12))&63
                for k,z in keys[f]:
                    if z!=y:
                        conflicts[k,j]+=1
                for k,g in rows[row]:
                    if f!=g and j==119:
                        shared[k,j]+=1
                keys[f].append((j,y))
                rows[row].append((j,f))
        print('P12 n119 opposite-label same-key pairs',sorted(conflicts.items()))
        print('P12 n119 distinct-tag same-row pairs with exit',sorted(shared.items()))


def analyze(data,mode,p,n,seq,miss):
    assert data.count(b'\nSITE ')==len(seq)
    if mode=='ct38' and sys.argv[1:]==['--witnesses']:
        witness(data,p,n)
    retired = word_bad = recent_bad = late_bad = exit_bad = body_bad = 0
    alias_episodes = alias_pairs = first = 0
    keys = []
    for i,((pc,h,pred,y),z) in enumerate(zip(events(data),seq,strict=True)):
        assert pc==0x103c and z==y
        j = i%(n+1)
        keys.append(lookup_delta(h))
        want = retired & ((1<<30)-1) if mode=='ct30' else ideal(retired)
        decoded = h if mode=='ct30' else decode(h)
        if h!=want and not first:
            first=i+1
        word_bad += h!=want
        recent_bad += ((retired^decoded)&((1<<29)-1))!=0
        late_bad += i>=n+1 and h!=want
        if j==n:
            exit_bad += y!=pred
            if i>n:
                aliases = sum(keys[k]==keys[n] for k in range(n-p,-1,-p))
                alias_pairs += aliases
                alias_episodes += bool(aliases)
            keys=[]
        else:
            body_bad += y!=pred
        retired = ((retired<<1)|y)&((1<<157)-1)
    assert exit_bad+body_bad==miss and not keys
    return (word_bad,recent_bad,late_bad,first,exit_bad,body_bad,alias_episodes,alias_pairs)


def archives(group,arms):
    with (base/(group+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    score = {(r['program'],r['model']+r['mode']):r for r in rows}
    assert set(score)=={(p,a) for p in expected for a in arms} and len(rows)==len(score)
    files = {}
    with tarfile.open(base/(group+'.tar.xz'),'r|xz') as t:
        for e in t:
            job,fn=e.name.split('/')
            assert (job,fn) not in files
            files[job,fn] = t.extractfile(e).read()
    for (name,arm),r in sorted(score.items()):
        job = name+'_'+arm
        p,n = expected[name]
        seq,ins,regs,payload = image(p,n)
        digest = sha256(payload).hexdigest()
        assert digest==r['sha256']==files[job,'code.sha256'].split()[0].decode()
        assert list(map(lambda x:int(x,16),files[job,'reg.out.hex'].split()))==regs
        text = files[job,'sim.log']
        assert b'Simulation result: pc_goal' in text and b'Assertion failed' not in text
        nr = lambda label: int(re.search(b'^'+label+rb': +(\d+)$',text,re.M)[1])
        assert ins==nr(b'Num of committed RISC-V-ops')==int(r['instructions'])
        assert nr(b'Elapsed cycles')==int(r['cycles'])
        retired = list(map(int,re.search(rb'^RETIRE_STATS (.+)$',text,re.M)[1].split()))
        assert retired==[int(r[k]) for k in ('conditional','direction_miss','target_miss',
                                            'jumps_before_goal','jump_miss_before_goal','unmatched')]
        assert retired[0]==len(seq) and retired[3]==len(seq)+4 and retired[5]==0
        if group=='rtl_patterns':
            assert int(re.search(rb'^E24_COUNTS (\d+)$',text,re.M)[1])==2*int(r['cycles'])
            yield name,arm,r,analyze(text,arm,p,n,seq,retired[1])
        else:
            yield name,arm,r,None


def main():
    reporting=sys.argv[1:]==['--witnesses']
    if len(sys.argv)==2 and not reporting:
        d=Path(sys.argv[1])
        for name,(p,n) in expected.items():
            for bad in (0,1):
                stem=d/(name+('_bad' if bad else ''))
                seq,_,_,payload=image(p,n,bad)
                assert stem.with_suffix('.hex').read_bytes()==payload
                assert stem.with_suffix('.trace').read_text()==''.join(f'4156 {v}\n' for v in seq)
        print('PASS 24 valid and perturbed reference images and outcome streams')
        return
    scores = {(name,a):r for name,a,r,_ in archives('patterns',modes)}
    out=(lambda row:None) if reporting else csv.writer(sys.stdout,lineterminator='\n').writerow
    out(('program arm conditional instructions cycles misses word_diff recent29_diff '
         'word_diff_after_episode1 first_diff_1based exit_misses body_misses '
         'same_phase_alias_episodes_after_episode1 same_phase_alias_pairs_after_episode1').split())
    for name,a,r,b in archives('rtl_patterns',('ct30','ct38')):
        assert r==scores[name,a]
        out([name,a,r['conditional'],r['instructions'],r['cycles'],r['direction_miss'],*b])


if __name__=='__main__':
    main()
