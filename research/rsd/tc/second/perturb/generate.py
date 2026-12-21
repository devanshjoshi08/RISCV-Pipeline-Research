"""Produce deterministic, same-code COBS image variants and functional evidence."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import os
import random
import subprocess as sp
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
NEW = HERE.parent/'newapps'
INPUTS = HERE.parent/'inputs'
sys.path.insert(0,str(INPUTS))
from build import digest,table,check_elf
from verify import replay

SOURCE = slice(0x2ed4,0x2ed4+5120)
EXPECTED = slice(0x1ac8,0x1ac8+5131)
TEXT = slice(0x1000,0x1ab8)
TEXTS = [('inih','ini.c'),('cobs','cobs.c'),('minmea','minmea.c'),('cmp','cmp.c')]


def encode(data):
    # Independent reference with one running block code per chunk.
    blocks = bytearray([0])
    token = 0
    for i,b in enumerate(data):
        if b:
            blocks.append(b)
        if not b or (len(blocks)-token==255 and i+1<len(data)):
            blocks[token]=len(blocks)-token
            token=len(blocks)
            blocks.append(0)
    blocks[token]=len(blocks)-token
    return bytes(blocks)


def runs(data):
    return [len(v) for v in data.split(b'\0')]


def variants(src,original):
    initial = original.split(b'\0')
    assert len(initial)==439 and len(initial[-1])==2
    yield 'control',0,'original',original
    for seed in range(101,105):
        shuffled=initial[:-1]
        random.Random(seed).shuffle(shuffled)
        result=b'\0'.join([*shuffled,initial[-1]])
        assert sorted(runs(result))==sorted(runs(original))
        yield 'perm',seed,'whole_runs',result
    nonzero=b''.join(initial[:-1])
    assert len(nonzero)-254*10==2140
    for seed in range(201,205):
        rng=random.Random(seed)
        long=set(rng.sample(range(438),10))
        while True:
            points=[-1]+sorted(rng.sample(range(2140+437),437))+[2140+437]
            sizes=[end-start-1 for start,end in zip(points,points[1:])]
            assert len(sizes)==438 and sum(sizes)==2140
            if max(sizes)<254:
                break
        chunks=[]
        offset=0
        for i,k in enumerate(sizes):
            n=k+(254 if i in long else 0)
            chunks.append(nonzero[offset:offset+n])
            offset+=n
        result=b'\0'.join([*chunks,initial[-1]])
        assert result.replace(b'\0',b'')==original.replace(b'\0',b'')
        assert len(chunks)==438 and offset==len(nonzero)
        yield 'redistribute',seed,'random_composition',result
    with (NEW/'sources.csv').open() as f:
        pins={(r['program'],r['path']):r['sha256'] for r in csv.DictReader(f)}
    for group,filename in TEXTS:
        path=src/group/filename
        assert digest(path)==pins[group,filename]
        result=bytearray(path.read_bytes()[:5120])
        assert not result.count(0)
        start=0
        for _ in range(10):
            i=result.find(b'\n',start+254,start+360)
            if i==-1: i=start+359
            result[i]=0
            start=i+1
        for i in range(start,len(result)):
            if result[i]==10 or i-start>=253:
                result[i]=0
                start=i+1
        assert all(254<=x<=359 for x in runs(result)[:10])
        assert max(runs(result)[10:])<254
        yield 'text',0,filename,bytes(result)


def bytes_only(blob,source,expected):
    assert len(source)==5120 and len(expected)==5131
    result=bytearray(blob)
    result[SOURCE]=source
    result[EXPECTED]=expected
    result=bytes(result)
    assert len(result)==len(blob) and result[TEXT]==blob[TEXT]
    assert result[:EXPECTED.start]==blob[:EXPECTED.start]
    assert result[EXPECTED.stop:SOURCE.start]==blob[EXPECTED.stop:SOURCE.start]
    assert result[SOURCE.stop:]==blob[SOURCE.stop:]
    return result


def symbols(elf):
    out=sp.check_output(['riscv64-elf-nm','-S','--defined-only',elf],text=True)
    syms={r[3]:[int(v,16) for v in r[:2]] for r in map(str.split,out.splitlines()) if len(r)==4}
    for name,pair in {'source':[SOURCE.start,5120],'expected':[EXPECTED.start,5131],
                      'benchmark':[0x16f8,0xc4],'verify':[0x17bc,0x78],
                      'answer':[0x800014f8,5131],'decoded':[0x800000f8,5120],
                      'cobs_encode':[0x1834,0x128],'cobs_decode':[0x195c,0x128]}.items():
        assert syms[name]==pair,(name,syms.get(name))
    return out


def check_output(rom,source,expected,fault):
    import unicorn as uc
    from unicorn import riscv_const as rv
    core=uc.Uc(uc.UC_ARCH_RISCV,uc.UC_MODE_RISCV32)
    core.mem_map(0,65536,uc.UC_PROT_READ|uc.UC_PROT_EXEC)
    core.mem_map(0x80000000,131072,uc.UC_PROT_READ|uc.UC_PROT_WRITE)
    core.mem_write(0,rom)
    # Match SoomRV startup MISA before software checks its floating point bit.
    def run(pc,stop):
        core.emu_start(pc,stop,count=2000000)
        assert core.reg_read(rv.UC_RISCV_REG_PC)==stop
    run(0x1000,0x1024)
    assert core.reg_read(rv.UC_RISCV_REG_A0)==0x4014112d
    core.reg_write(rv.UC_RISCV_REG_A0,0x40941105)
    run(0x1024,0x17bc)
    assert core.mem_read(0x800014f8,5131)==expected
    assert core.mem_read(0x800000f8,5120)==source
    if fault:
        core.mem_write(0x800014f8,bytes([expected[0]^1]))
    run(0x17bc,0x1004)
    value=core.reg_read(rv.UC_RISCV_REG_A0)
    assert value==(0 if fault else 0x600d0001)
    return f'{value:08x}'


def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    import unicorn
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('newapps',type=Path)
    ap.add_argument('root',type=Path)
    args=ap.parse_args()
    new=args.newapps.resolve()
    base=new/'work'
    out=args.root.resolve()/'batch'
    work=args.root.resolve()/'work'
    out.mkdir(parents=True)
    work.mkdir()
    check_elf(base,'cobs')
    elf=base/'cobs.elf'
    elfbytes=elf.read_bytes()
    syms=symbols(elf)
    rom=(base/'cobs.rom').read_bytes()
    row=table(NEW/'manifest.csv')['cobs']
    assert sha256(rom).hexdigest()==row['rom_sha256']
    for sl in [TEXT,SOURCE,EXPECTED]:
        assert elfbytes[sl]==rom[sl]
    ref=work/'reference'
    sp.run([os.getenv('CC','cc'),'-O2','-std=c11','-Wall','-Wextra','-Werror',
            INPUTS/'reference.c','-o',ref],check=True)
    rows,checks=[],[]
    for i,(category,seed,fixture,data) in enumerate(variants(new/'src',rom[SOURCE])):
        name='cobs_'+category+(str((i-1)%4+1) if i else '')
        lens=runs(data)
        assert len(data)==5120 and sum(n//254 for n in lens)==10
        if category!='text':
            assert len(lens)==439 and data[-2:]==rom[SOURCE][-2:]
        expected=encode(data)
        assert len(expected)==5131 and 0 not in expected
        patch=bytes_only(rom,data,expected)
        output_elf=work/(name+'.elf')
        output_elf.write_bytes(bytes_only(elfbytes,data,expected))
        assert symbols(output_elf)==syms
        raw=work/(name+'.bin')
        sp.run(['riscv64-elf-objcopy','-O','binary',output_elf,raw],check=True)
        assert (bytes(4096)+raw.read_bytes()).ljust(65536,b'\0')==patch
        hexdump=''.join(patch[i:i+16][::-1].hex()+'\n' for i in range(0,65536,16))
        for d in [work,out]:
            (d/(name+'.rom')).write_bytes(patch)
            (d/(name+'.hex')).write_text(hexdump)
        check_elf(work,name)
        clean,corrupt=[check_output(patch,data,expected,fault) for fault in (False,True)]
        trace=out/(name+'.trace')
        regs,counters=sp.check_output([ref,out/(name+'.rom'),trace,'2000000'],text=True).splitlines()
        n,cond,jal,jalr,unknown=map(int,counters.split())
        assert not unknown and regs.split()[10]==clean and trace.stat().st_size==24*n
        (out/(name+'.regs')).write_text(' '.join(regs.split())+'\n')
        r=dict(program=name,group='perturb',instructions=n,conditional=cond,
               jal_before_goal=jal,jalr_before_goal=jalr,traps=0,never_written_bytes_read=unknown)
        for ext in ['hex','rom','trace','regs']:
            r[ext+'_sha256']=digest(out/(name+'.'+ext))
            if not i: assert r[ext+'_sha256']==row[ext+'_sha256'],ext
        if not i: assert output_elf.read_bytes()==elfbytes
        rows.append(r)
        checks.append(dict(program=name,category=category,seed=seed,fixture=fixture,
                           zero_count=len(lens)-1,chunks=sum(n//254 for n in lens),maxrun=max(lens),
                           last_run=lens[-1],long_runs=sum(n>=254 for n in lens),
                           changed_bytes=sum(a!=b for a,b in zip(rom,patch)),clean_a0=clean,fault_a0=corrupt,
                           source_sha256=sha256(data).hexdigest(),expected_sha256=sha256(expected).hexdigest(),
                           text_sha256=sha256(patch[TEXT]).hexdigest(),elf_sha256=digest(output_elf)))
        print(name,n,cond,len(lens)-1,flush=True)
    assert len(rows)==len(set(r['rom_sha256'] for r in rows))==13
    write(out/'checks.csv',checks)
    evidence=replay(out,Path(unicorn.__file__).resolve().parent,[r['program'] for r in rows])
    (out/'unicorn.csv').write_bytes(evidence)
    write(out/'manifest.csv',rows)


if __name__=='__main__':
    main()
