"""Counter freshness and cold-start sensitivity on a small sample, for hypothesis screening only."""
import concurrent.futures as futures, subprocess as sp,sys,csv,hashlib,re
from pathlib import Path
here=Path(__file__).resolve().parent
proc=Path(sys.argv[1]).resolve()/'Processor'
dest=Path(sys.argv[2]).resolve()
repeat=int(sys.argv[3])
assert repeat in (8,24)
dest.mkdir(exist_ok=True,parents=True)
def run(*args):
    sp.run(args, cwd=dest,check=True)
def write_csv(fn,items):
    with open(dest/fn,'w') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)
def hexfile(b):
    return ''.join(b[x:x+16][::-1].hex()+'\n' for x in range(0,len(b),16))
run('riscv64-elf-gcc',f'-DPASSES={repeat}','-march=rv32im','-mabi=ilp32','-nostdlib','-Wl,-Ttext=0,-e,0x1004',here/'repeat.S','-o','loop.elf')
run('riscv64-elf-objcopy','-O','binary','-j','.text','loop.elf','loop.bin')
overlay=(dest/'loop.bin').read_bytes()
assert len(overlay)==0x1c14
with open(here/'inputs/pilot.csv') as f:
    prior={(row['program'],10 if row['variant']=='stock10' else 6):row for row in csv.DictReader(f)}
progs=['branch_heavy','compute_heavy','sort']
for p in progs:
    raw=(here/'inputs'/(p+'.rom')).read_bytes()
    assert hashlib.sha256(hexfile(raw).encode()).hexdigest()==prior[p,10]['sha256']
    assert not any(raw[0x1c00:]) and raw[0x1010:0x1014].hex()=='6ff05fff'
    loop=bytearray(raw)
    for i,j in [(0x1010,0x1014),(0x1c00,0x1c14)]:
        loop[i:j]=overlay[i:j]
    for n,b in [(1,raw),(repeat,loop)]:
        (dest/f'{p}_{n}.rom').write_bytes(b)
def test(args):
    p,n,h,r=args
    key=f'{p}_{n}_{h}_{r}'
    d=dest/key
    d.mkdir(exist_ok=True)
    code=hexfile((dest/f'{p}_{n}.rom').read_bytes())
    (d/'code.hex').write_text(code)
    with open(d/'sim.log','w') as f:
        sp.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={h}',f'+REREAD={r}','+MAX_TEST_CYCLES=8000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=proc/'Src',stdout=f,stderr=sp.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    def count(label): return int(re.search(re.escape(label)+r':\s*(\d+)',log).group(1))
    regs=[int(s,16) for s in (d/'reg.out.hex').read_text().splitlines()]
    controls=prior[p,h]
    assert f'PROBE bits {h} reread {r}' in log and 'Simulation result: pc_goal' in log
    assert regs[10]==int(controls['host_expected'],16) and regs[32]==0x1004
    if n>1: assert regs[27]==n and regs[26]==(regs[10]*n)&0xffffffff
    cycles=count('Elapsed cycles')
    inst=count('Num of committed RISC-V-ops')
    if n==1 and r==0:
        assert all(int(controls[k])==v for k,v in [('cycles',cycles),('instructions',inst),('branch_miss',count('Num of branch prediction misses')),('decode_miss',count('Num of branch prediction misses detected on decode'))])
    wr,dh,cross,q=map(int,re.search(r'UPDATES (\d+) DIFF (\d+) CROSS (\d+) QUEUED (\d+)',log).groups())
    row=dict(program=p,calls=n,history=h,reread=r,cycles=cycles,instructions=inst,writes=wr,value_diff=dh,threshold_diff=cross,queued=q,hex_sha256=hashlib.sha256(code.encode()).hexdigest())
    marks=[tuple(int(x,base) for x,base in zip(values,(16,10,10))) for values in re.findall(r'MARKER (\w+) (\d+) (\d+)',log)]
    assert len(marks)==n*2
    windows=[]
    for i,(a,b) in enumerate(zip(marks[::2],marks[1::2]),1):
        assert a[0]==0x1008 and b[0]==0x100c
        windows.append(dict(program=p,calls=n,history=h,reread=r,iteration=i,cycles=b[1]-a[1],instructions=b[2]-a[2]))
    print(key,cycles,dh,cross,'per call',[w['cycles'] for w in windows],flush=True)
    return row,windows
jobs=[(p,n,h,r) for n in (1,repeat) for p in progs for r in [0,1] for h in [10,6]]
with futures.ThreadPoolExecutor(4) as ex: data=list(ex.map(test,jobs))
rows=[d[0] for d in data]
windows=[w for d in data for w in d[1]]
for p in progs:
    assert len({w['instructions'] for w in windows if w['program']==p})==1
    for n in (1,repeat):
        assert len({(w['instructions'],w['hex_sha256']) for w in rows if w['program']==p and w['calls']==n})==1
write_csv('runs.csv',rows)
write_csv('windows.csv',windows)
