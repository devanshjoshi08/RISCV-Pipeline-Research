"""Independently split the locked reference traces at function boundaries."""
import argparse
import bisect
import csv
from hashlib import sha256
from pathlib import Path
import struct
import subprocess

HERE=Path(__file__).resolve().parent
APPS=HERE.parent/'apps'
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
REGIONS=('startup','driver','calls','check')
# Explicit names match the intervals used for the input audit.
ENTRY={
    'smaz':('smaz_compress','smaz_decompress'),
    'quadsort':('quadsort_swap32',),
    'tinyregex':('re_compile','re_matchp'),
    'gifstb':('stbi_load_from_memory',),
    'tomlc99':('toml_parse','toml_free','toml_table_at','toml_raw_in','toml_raw_at'),
    'yxml':('yxml_init','yxml_parse','yxml_eof'),
}

def table(name):
    with (APPS/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def records(name):
    rows=[r for r in table(name) if name!='attempts' or r['status']=='pass']
    assert [r['program'] for r in rows]==list(ENTRY)
    return {r['program']:r for r in rows}

def reference():
    sites={p:{} for p in ENTRY}
    for r in table('sites'):
        p=r['program']
        pc,n,t,target=map(int,(r['pc'],r['count'],r['taken'],r['target']))
        w=int(r['word'],16)
        d=((w>>20)&0x7e0)|((w>>7)&30)|((w&128)<<4)
        if w>>31:
            d-=4096
        assert w&127==99 and pc+d==target and d!=4
        assert 4096<=pc<65536 and 4096<=target<65536 and not ((target|pc)&3)
        assert pc not in sites[p] and 0<=t<=n and n
        sites[p][pc]=(n,t,w,target)
    for p,r in records('manifest').items():
        assert list(sites[p])==sorted(sites[p])
        assert sum(n for n,*_ in sites[p].values())==int(r['conditional'])
        assert sum(v[1] for v in sites[p].values())==int(records('unicorn')[p]['taken'])
    return sites

def parse(app,p,sites):
    m=records('manifest')[p]
    a=records('audit')[p]
    b=records('attempts')[p]
    prog=app/'work'/(p+'.elf')
    assert sha256(prog.read_bytes()).hexdigest()==records('elf')[p]['elf_sha256']
    names={}
    for line in subprocess.check_output(['riscv64-elf-nm','--format=posix',prog],text=True).splitlines():
        name,typ,addr,*_=line.split()
        if typ in ('t','T'):
            names[int(addr,16)]=name
    starts=sorted(names)
    funcs={k:addr for addr,k in names.items()}
    kernel={funcs[k] for k in ENTRY[p]}
    enter=funcs['benchmark_body']
    trace=(app/'batch'/(p+'.trace')).read_bytes()
    assert sha256(trace).hexdigest()==m['trace_sha256']
    assert len(trace)==24*int(m['instructions'])
    counts={pc:[0]*8 for pc in sites}
    instructions=[0]*4
    pc_next=0x1000
    ra=0
    phase=0
    called=0
    body_ret=ret=None
    for pc,w,nxt,rd,val,flags in struct.iter_unpack('<6I',trace):
        assert pc==pc_next
        pc_next=nxt
        if pc==ret:
            assert phase==2
            phase,ret=1,None
        if pc==body_ret:
            assert phase==1
            phase,body_ret=3,None
        if pc==enter:
            assert phase==0
            phase,body_ret=1,ra
        if pc in kernel and phase!=2:
            assert phase==1
            phase,ret=2,ra
            called+=1
        instructions[phase]+=1
        if rd==1:
            ra=val
        if w&127==99:
            _,_,word,target=sites[pc]
            assert w==word and nxt in (pc+4,target) and (flags==3)==(nxt==target) and flags in (1,3)
            counts[pc][phase]+=1
            counts[pc][phase+4]+=int(nxt==target)
        else:
            assert not (flags&1)
    assert phase==3 and pc==pc_next==0x1004 and called==int(a['kernel_calls'])
    assert instructions[2]==int(a['kernel']) and instructions[1]+instructions[2]==int(b['body'])
    summary=[sum(v[i] for v in counts.values()) for i in range(4)]
    assert summary[2]==int(a['kernel_cond']) and summary[1]+summary[2]==int(b['body_cond'])
    print(p,'retired',instructions,'conditional',summary)
    for pc,(n,t,w,target) in sites.items():
        cnt=counts[pc]
        assert sum(cnt[:4])==n and sum(cnt[4:])==t
        name=names[starts[bisect.bisect_right(starts,pc)-1]]
        yield dict(program=p,pc=pc,symbol=name,**dict(zip(REGIONS,cnt[:4])),
                    **{reg+'_taken':cnt[i+4] for i,reg in enumerate(REGIONS)})

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app',type=Path,help='Full generated applications scratch root, with batch/ and work/')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    rows=[r for p,sites in reference().items() for r in parse(args.app,p,sites)]
    import io
    stream=io.StringIO()
    w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    dest=HERE/'phases.csv'
    if args.write:
        dest.write_bytes(stream.getvalue().encode())
    else:
        assert dest.read_bytes()==stream.getvalue().encode()
