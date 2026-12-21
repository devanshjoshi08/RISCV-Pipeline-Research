"""Independent recount from original RTL and both shadow PAIR archives."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import tarfile
import statistics

if not __debug__:
    raise RuntimeError('checks must be enabled')
root=Path(__file__).resolve().parent.parent
stages=('shadow','targets')
lo=(1<<29)-1

def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))

refs={r['program']:r for r in read('unseen/audit.csv')}
regs={r['program']:[int(z,16) for z in r['x0_through_x31'].split()]+[0x1004]+[0]*32
      for r in read('unseen/reference.csv')}
images={r['program']:r['sha256'] for r in read('unseen/branches.csv')}
scores={(r['stage'],r['program'],int(r['leader'])):r for r in read('shadow/scores.csv')}
leaders={(r['program'],int(r['mode'])):r for r in read('run/rtlnew.csv')}
assert len(scores)==44 and len(refs)==11 and len(leaders)==22

def jobs(file):
    checked=set()
    with tarfile.open(root/file,'r|xz') as t:
        for e in t:
            job,fn=e.name.split('/')
            p,mode=job.rsplit('_ct',1)
            mode=int(mode)
            assert (job,fn) not in checked and (p,mode) in leaders
            checked.add((job,fn))
            data=t.extractfile(e).read()
            if fn=='code.sha256':
                assert data.split()[0].decode()==images[p]
            elif fn=='reg.out.hex':
                assert list(map(lambda z:int(z,16),data.split()))==regs[p]
            elif fn=='serial.out.txt':
                assert not data
            else:
                assert fn=='sim.log' and data.startswith(f'E22 {mode} 1\n'.encode())
                assert b'Simulation result: pc_goal' in data and b'Assertion failed' not in data
                yield p,mode,data
    assert len(checked)==88


def scan(p,mode,data,stage):
    seq=sha256()
    identity=sha256()
    raw=filtered=0
    n=hit=skip=rd=fd=changed=active=0
    raw_bad=p12_bad=win=loss=0
    by_kind=[0,0,0]  # same word, changed marker, changed age
    bits=bytearray()
    for line in data.splitlines():
        if not line.startswith(b'PAIR'):
            continue
        tag,pc,h1,h2,ok,z1,z2,y=line.split()
        assert tag==b'PAIR' and ok in (b'0',b'1') and y in (b'0',b'1')
        assert z1 in (b'0',b'1') and z2 in (b'0',b'1')
        seq.update(pc+b' '+y+b'\n')
        identity.update(b'SITE '+pc+b' '+h1+b' '+z1+b' '+y+b'\n')
        if mode==38:
            z1,z2=z2,z1
            h1,h2=h2,h1
        a,b=int(h1),int(h2)
        assert 0<=a<1<<30 and 0<=b<1<<30
        # Check the relation from the raw history, avoiding the observer decoder.
        repeated = (a&4095) | ((a&4095)<<12) | ((a&63)<<24)
        is_short = is_active = False
        if (a^(a>>12))&1023:
            assert a==b
        elif a!=repeated:
            assert b==((a & lo) | ((~repeated)&(1<<29)))
            is_short=a!=b
        else:
            assert not ((a^b)&~(127<<22))
            is_active=a!=b
        n+=1
        active+=is_active
        changed+=a!=b
        r=z1!=y
        v=z2!=y
        raw_bad+=r
        p12_bad+=v
        win+=r and not v
        loss+=v and not r
        by_kind[2 if is_active else int(is_short)]+=v-r
        got=ok==b'1'
        assert got or z1==z2
        hit+=got
        rd+=(a&lo)!=raw
        fd+=(a&lo)!=filtered
        raw=((raw<<1)+(y==b'1'))&lo
        if got or y==b'1':
            filtered=((filtered<<1)+(y==b'1'))&lo
        else:
            skip+=1
        bits.append(int(r)+2*int(v)+4*int(got))
    assert seq.hexdigest()==refs[p]['pc_outcome_sha256']
    assert n==int(refs[p]['conditional'])
    if stage=='shadow':
        assert identity.digest()==rtl[p,mode]
    vec=lambda key: list(map(int,re.search(b'^'+key+rb' (.+)$',data,re.M)[1].split()))
    retired=vec(b'RETIRE_STATS')
    assert retired[1]==(raw_bad if mode==30 else p12_bad) and retired[0]==n and retired[-1]==0
    assert retired[3]==int(refs[p]['jal_before_goal'])+int(refs[p]['jalr_before_goal'])
    cycles=int(re.search(rb'^Elapsed cycles: +(\d+)$',data,re.M)[1])
    q=vec(b'SERVICE_STATS')
    assert q[0]==q[1]+q[2] and q[4]==0 and vec(b'MODEL_EVENTS')==[2*cycles,q[1]]
    if stage=='targets':
        req,taken,writes,over=vec(b'BTB_TC')
        assert req>=taken and req==writes and over==0
        btb=[req,taken,writes,over]
    else:
        assert b'BTB_TC ' not in data
        btb=['']*4
    values=[stage,p,mode,cycles,n,hit,skip,rd,fd,changed,active,raw_bad,p12_bad,win,loss,*btb]
    assert list(map(str,values))==list(scores.pop((stage,p,mode)).values())
    return (raw_bad,p12_bad,cycles),bits,by_kind


rtl={}
for p,mode,data in jobs('run/rtlnew.tar.xz'):
    rtl[p,mode]=sha256(b''.join(line for line in data.splitlines(True) if line.startswith(b'SITE '))).digest()
assert len(rtl)==22
print('stage program raw_led_delta p12_led_delta observed within between interaction')
for stage in stages:
    rows={(r['program'],int(r['mode'])):r for r in read('shadow/'+stage+'.csv')}
    if stage=='shadow':
        assert rows==leaders
    by_arm={30:[0]*3,38:[0]*3}
    table={}
    counts=Counter()
    evtbits={}
    for p,mode,data in jobs('shadow/'+stage+'.tar.xz'):
        result,bits,kind=scan(p,mode,data,stage)
        table[p,mode]=result
        assert result[2]==int(rows[p,mode]['cycles'])
        assert result[mode==38]==int(rows[p,mode]['direction_miss'])
        by_arm[mode]=[a+b for a,b in zip(by_arm[mode],kind)]
        evtbits[p,mode]=bits
        if (p,30) in evtbits and (p,38) in evtbits:
            counts.update((x+8*y) for x,y in zip(evtbits.pop((p,30)),evtbits.pop((p,38)),strict=True))
    assert not evtbits and len(table)==22
    v=[]
    ratios=[]
    for p in sorted(refs):
        a,b,r=table[p,30]
        c,d,s=table[p,38]
        ratios.append(s/r)
        v.append([a,b,c,d])
        within=(b-a+d-c)/2
        between=(c-a+d-b)/2
        assert within+between==d-a
        print(stage,p,b-a,d-c,d-a,within,between,d-c-b+a)
    a,b,c,d=map(sum,zip(*v))
    print(stage,'TOTAL',b-a,d-c,d-a,(b-a+d-c)/2,(c-a+d-b)/2,d-c-b+a)
    print('matrix',a,b,c,d,'cycles_pct',f'{(statistics.geometric_mean(ratios)-1)*100:+.6f}')
    for m in by_arm:
        print('leader',m,'within by unchanged, marker, age',*by_arm[m])
    # Each byte stores raw/P12 error and conditional hit under each leader.
    n=sum(counts.values())
    diff=sum(v for k,v in counts.items() if bool(k&4)!=bool(k&32))
    diag=sum(v*(((k>>4)&1)-(k&1)) for k,v in counts.items())
    hitdiag=sum(v*(((k>>4)&1)-(k&1)) for k,v in counts.items() if bool(k&4)!=bool(k&32))
    states=sum(v for k,v in counts.items() if bool(k&1)!=bool(k&16))
    assert diag==d-a
    print('paired events',n,'conditional_hit_disagreements',diff,'diagonal_difference_there',hitdiag,
          'leader_disagreements',states)
assert not scores
print('PASS all 44 score rows, original RTL identities, PC/outcome digests and machine state')
