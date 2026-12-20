"""Check the preselected CNT pair against architectural branches and classify key changes."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv
import struct
import sys
import unicorn
from unicorn import riscv_const as rv

root=Path(__file__).resolve().parents[1]
base=Path(sys.argv[1])
with (root/'extended/streams.csv').open() as f:
    ref=next(r for r in csv.DictReader(f) if r['program']=='cnt')


def trace(side):
    d=base/('pair-'+side)
    rom=b''.join(bytes.fromhex(x)[::-1] for x in (d/'cnt.hex').read_text().split())
    with (d/'branches.csv').open() as f:
        expected=next(r for r in csv.DictReader(f) if r['program']=='cnt')
    assert expected['sha256']==sha256((d/'cnt.hex').read_bytes()).hexdigest()
    cpu=unicorn.Uc(unicorn.UC_ARCH_RISCV,unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,rom)
    pcs=[]
    def record(machine,addr,size,unused):
        pcs.append(addr)
        if addr==0x1004:
            machine.emu_stop()
    cpu.hook_add(unicorn.UC_HOOK_CODE,record)
    cpu.emu_start(0x1000,0,count=500000)
    assert cpu.reg_read(rv.UC_RISCV_REG_A0)==0x600d0001 and pcs[-1]==0x1004
    assert len(pcs)==int(expected['instructions'])
    cond=[(pc,int(nxt!=pc+4)) for pc,nxt in zip(pcs,pcs[1:]) if rom[pc]&127==99]
    digest=sha256(b''.join(struct.pack('<H',pc|y) for pc,y in cond)).hexdigest()
    assert len(cond)==int(expected['conditional']) and digest==ref['stream_sha256_'+side]
    # The branch at Sum+0x34 selects the nonnegative input stream.
    signs=[y for pc,y in cond if pc==0x1780]
    assert len(signs)==100*519 and sum(signs)==50*519 and signs[:100]*519==signs
    if side=='a':
        assert signs[:100]==[0]*50+[1]*50
    print(side,len(pcs),'instructions',len(cond),'conditionals',len(signs),'sign tests',
          sum(a!=b for a,b in zip(signs[:99],signs[1:100])),'sign transitions per call')
    return cond


def classify(stream):
    raw=age=0
    full=True
    changes=Counter()
    locations=Counter()
    for i,(pc,y) in enumerate(stream):
        pat=(0,0x15555555,0x2aaaaaaa,0x3fffffff)[raw&3]
        suffix=(raw^pat)&0x3fffff==0
        if full and age:
            changes['age']+=1
            locations[hex(pc)]+=1
        elif suffix and not full and ((raw^pat)&0x20000000)==0:
            changes['short']+=1
            locations[hex(pc)]+=1
        raw=((raw<<1)|y)&0x3fffffff
        now=raw in (0,0x15555555,0x2aaaaaaa,0x3fffffff)
        if now:
            age=max(0,age-1) if full else 127
        full=now
    print('Age differences',changes['age'],'short differences',changes['short'],'at',locations.most_common())


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Checks require assertions')
    a,b=trace('a'),trace('b')
    prefix=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
    assert prefix==int(ref['common_prefix'])
    print('Common branch prefix',prefix)
    for stream in (a,b):
        classify(stream)
    if len(sys.argv)>2:
        root=Path(sys.argv[2])
        def sites(model):
            with (root/('cnt_ct'+model)/'sim.log').open() as f:
                return [tuple(map(int,row.split()[1:])) for row in f if row.startswith('SITE ')]
        left,right=sites('30'),sites('31')
        changed,different,net=Counter(),Counter(),Counter()
        suffix=Counter()
        exposure=Counter()
        corrected=regressed=key_net=0
        for i,((pc,y),(p,h,x,z),(q,g,w,t)) in enumerate(zip(b,left,right,strict=True)):
            assert pc==p==q and y==z==t
            effect=(w!=y)-(x!=y)
            pattern=(0,0x15555555,0x2aaaaaaa,0x3fffffff)[g&3]
            repeats=(g^pattern)&0x3fffff==0
            rich=repeats and (g^pattern)&0x20000000==0
            coded=(pattern if rich else g)&0x1fffffff
            if i>=prefix:
                exposure['unequal_decoded']+=coded!=(h&0x1fffffff)
                exposure['matching_suffix']+=repeats
                exposure['active_age']+=rich and g!=pattern
                exposure['changed_predictions_at_suffix']+=repeats and x!=w
                exposure['changed_predictions_at_age']+=rich and g!=pattern and x!=w
                exposure['net_errors_at_age']+=effect if rich and g!=pattern else 0
                exposure['net_errors_at_suffix']+=effect if repeats else 0
            if h!=g:
                changed[hex(pc)]+=1
                key_net+=effect
                if i>=prefix:
                    suffix[hex(pc)]+=1
            if x!=w:
                different[hex(pc)]+=1
                net[hex(pc)]+=effect
                corrected+=effect<0
                regressed+=effect>0
        assert sum(net.values())==345
        print('RTL pair B changed histories',changed.most_common(),'after divergence',suffix.most_common())
        print('RTL pair B after divergent signs',dict(exposure))
        print('RTL pair B corrected/regressed',corrected,regressed,'net errors at changed histories',key_net)
        print('RTL pair B prediction changes',different.most_common(),'net additional errors',net.most_common())
