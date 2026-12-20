"""Reference conditional branch stream. Binary records = little-endian PC, dynamic ordinal and outcome."""
from pathlib import Path
import csv,hashlib,struct,sys
import unicorn
from unicorn import riscv_const as rv

def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def trace(path,ref,stats,out):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==stats['sha256']
    image=b''.join(bytes.fromhex(x)[::-1] for x in path.read_text().splitlines())
    assert len(image)==65536
    cpu=unicorn.Uc(unicorn.UC_ARCH_RISCV,unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,image)
    outbuf=bytearray()
    ordinal=0
    prev=None
    def step(uc,pc,size,data):
        nonlocal ordinal,prev
        if prev is not None:
            a,t=prev
            assert pc in (a+4,t) and t!=a+4,(a,t,pc)
            outbuf.extend(struct.pack('<IIB',a,ordinal,int(pc==t)))
            prev=None
        ordinal+=1
        if pc==0x1004:
            uc.emu_stop()
        else:
            assert size==4 and pc<len(image)
            if image[pc]&127==99:
                op=struct.unpack_from('<I',image,pc)[0]
                delta=((op>>7&1)<<11)|((op>>8&15)<<1)|((op>>25&63)<<5)
                if op>>31:delta-=4096
                prev=pc,pc+delta
    cpu.hook_add(unicorn.UC_HOOK_CODE,step)
    cpu.emu_start(0x1000,0,count=int(ref['instructions'])+16)
    assert cpu.reg_read(rv.UC_RISCV_REG_PC)==0x1004 and prev is None
    assert ordinal==int(ref['instructions'])==int(stats['instructions'])
    assert len(outbuf)==9*int(stats['conditional'])
    assert [cpu.reg_read(getattr(rv,f'UC_RISCV_REG_X{i}')) for i in range(32)]==[int(z,16) for z in ref['x0_through_x31'].split()]
    (out/(path.stem+'.br')).write_bytes(outbuf)
    print(path.stem,ordinal,len(outbuf)//9,hashlib.sha256(outbuf).hexdigest(),flush=True)
if __name__=='__main__':
    if not __debug__:raise ValueError('checks required')
    out=Path(sys.argv[1]);out.mkdir()
    for folder,table in zip(sys.argv[2::2],sys.argv[3::2],strict=True):
        d=Path(folder)
        refs={r['program']:r for r in read(d/'reference.csv')}
        rows=read(Path(table))
        assert len(rows)==len(refs)
        for row in rows:
            name=row['program']
            assert not (out/(name+'.br')).exists()
            trace(d/(name+'.hex'),refs[name],row,out)
