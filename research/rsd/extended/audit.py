"""Check the archived 28 cases and compare paired conditional branch streams."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess as sp
import sys

import unicorn
from unicorn import riscv_const as rv

sys.dont_write_bytecode = True
from prepare import HERE, PROGRAMS, write_csv


def read(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert [row['program'] for row in rows] == list(PROGRAMS), path
    return {row['program']:row for row in rows}


def binary(folder, name):
    return b''.join(bytes.fromhex(x)[::-1] for x in (folder/(name+'.hex')).read_text().splitlines())


def code(folder, name):
    sections = sp.check_output(['riscv64-elf-objdump','-h',folder/(name+'.elf')],text=True)
    m = re.search(r'^\s*\d+\s+\.text\s+(\w+)\s+(\w+)',sections,re.M)
    length, start = map(lambda n:int(n,16),m.groups())
    assert start == 0x1000 and length
    text = binary(folder,name)[start:start+length]
    assert len(text) == length
    return text


def stream(folder, name, row):
    rom = binary(folder,name)
    cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,rom)
    trace = []
    pending = None
    count = 0

    def visit(uc,pc,size,_):
        nonlocal pending,count
        count += 1
        if pending is not None:
            branch, target = pending
            assert pc in (branch+4,target) and target != branch+4
            trace.append(branch | int(pc==target))
            pending = None
        if pc==0x1004:
            uc.emu_stop()
        elif (rom[pc]&127)==0x63:
            op = int.from_bytes(rom[pc:pc+4],'little')
            offset = ((op>>7)&0x1e) | ((op>>20)&0x7e0) | ((op&0x80)<<4) | ((op>>31)<<12)
            pending = pc, pc + (offset if offset<4096 else offset-8192)

    cpu.hook_add(unicorn.UC_HOOK_CODE,visit)
    cpu.emu_start(0x1000,0,count=3_000_000)
    assert cpu.reg_read(rv.UC_RISCV_REG_PC)==0x1004 and cpu.reg_read(rv.UC_RISCV_REG_A0)==0x600d0001
    assert len(trace)==int(row['conditional']) and count==int(row['instructions'])
    return trace


def fingerprint(trace):
    return sha256(struct.pack(f'<{len(trace)}H',*trace)).hexdigest()


def check(work):
    branch = {}
    for profile in ('.','long','pair-a','pair-b'):
        folder = work/profile
        for file in ('branches.csv','reference.csv','manifest.csv'):
            assert (folder/file).read_bytes()==(HERE/profile/file).read_bytes(), (folder,file)
        ref = read(folder/'reference.csv')
        branch[profile] = read(folder/'branches.csv')
        stock = read(HERE/profile/'stock.csv')
        manifest = read(folder/'manifest.csv')
        for p in PROGRAMS:
            r,s,m,b = ref[p],stock[p],manifest[p],branch[profile][p]
            assert s['status']=='PASS' and s['registers']=='32' and s['pc']=='00001004'
            assert s['a0']==r['a0']=='600d0001' and r['corrupt_a0']=='00000000'
            assert s['instructions']==r['instructions']==b['instructions']==m['instructions']
            assert s['sha256']==b['sha256']==m['hex_sha256']==sha256((folder/(p+'.hex')).read_bytes()).hexdigest()
            assert (folder/(p+'.regs')).read_text().split()==r['x0_through_x31'].split()+['00001004']
    pairs = read(work/'pairs.csv')
    baseline, longer = read(work/'manifest.csv'), read(work/'long/manifest.csv')
    a,b = work/'pair-a', work/'pair-b'
    results = []
    for p in PROGRAMS:
        assert int(longer[p]['repetitions'])==4*int(baseline[p]['repetitions'])
        assert code(work,p)==code(work/'long',p)
        assert code(a,p)==code(b,p) and sha256(code(a,p)).hexdigest()==pairs[p]['text_sha256']
        ta,tb = [stream(folder,p,branch[folder.name][p]) for folder in (a,b)]
        prefix = next((i for i,(x,y) in enumerate(zip(ta,tb)) if x!=y), min(len(ta),len(tb)))
        row = dict(program=p, branches_a=len(ta), branches_b=len(tb), common_prefix=prefix,
                   identical_stream=int(ta==tb), stream_sha256_a=fingerprint(ta), stream_sha256_b=fingerprint(tb))
        results.append(row)
        print(p,len(ta),len(tb),'common prefix',prefix,'identical',ta==tb,flush=True)
    write_csv(work/'streams.csv',results)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without Python -O')
    check(Path(sys.argv[1]).resolve())
