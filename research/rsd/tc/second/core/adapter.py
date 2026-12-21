"""Bare-metal memory map and read-only retirement monitor for SoomRV."""
from pathlib import Path
import sys,shutil
art=Path(__file__).resolve().parent
root=Path(sys.argv[1])
def edit(file,old,new,n=1):
    p=root/'src'/file
    s=p.read_text()
    assert s.count(old)==n,(p,old)
    p.write_text(s.replace(old,new))
edit('Config.sv',"`define ENTRY_POINT (32'h8000_0000)","`define ENTRY_POINT (32'h0000_1000)")
edit('Config.sv',"((addr) < 32'h8000_0000)","((addr) >= 32'h0001_0000 && (addr) < 32'h8000_0000)")
edit('Config.sv',"((addr) >= 32'h80000000 && (addr) < 32'h90000000)","((addr) < 32'h0001_0000 || ((addr) >= 32'h80000000 && (addr) < 32'h8002_0000))")
# 128 KiB per bank. Lower 64 KiB of bank zero is loaded from the ROM image.
edit('ExternalAXISim.sv','MADDR_LEN = 28','MADDR_LEN = 18')
edit('ExternalAXISim.sv','if (addr[31]) begin',"if (addr[31] || (addr<32'h10000)) begin",2)
edit('ExternalAXISim.sv','mem[addr[$clog2(BWIDTH) +: MADDR_LEN]]','mem[{addr[31],addr[16:$clog2(BWIDTH)]}]',2)
edit('ExternalAXISim.sv','// RTL sim input',"""// Load before reset. Input address 0x1000 maps to byte offset 0x1000.
initial begin
    string rompath;
    if (!$value$plusargs("ROM=%s",rompath)) $fatal("missing ROM");
    for(integer i=0;i<MEM_LEN;i++) mem[i]='0;
    $readmemh(rompath,mem,0,4095);
end
// RTL sim input""")
edit('Core.sv','endmodule',(art/'monitor.svh').read_text()+'\n'+(art.parent/'inputs/monitor_checks.svh').read_text()+'\nendmodule')
for n,d in [('Study.mk','Study.mk'),('study.cpp','sim/study.cpp')]:shutil.copyfile(art/n,root/d)
# Write Verilator 5.052-compatible scalar reductions.
for f,op in [('CacheWriteInterface.sv','&'),('InstrAligner.sv','|'),('PrefetchIssuer.sv','|'),('PrefetchIssuer.sv','&')]:
    edit(f,'!'+op,'~'+op)
# On Verilator 5.052, unqualified initializers inside procedural blocks
# run only at time zero. Use per-invocation lifetimes for the corresponding
# temporaries. Keep registers, nets and initial blocks intact.
from collections import Counter
from hashlib import sha256
spots=Counter(tuple(line.split()) for line in (art/'lifetime.txt').read_text().splitlines())
for f in sorted({a for a,b in spots}):
    p=root/f;s=p.read_text().splitlines(keepends=True)
    for i,line in enumerate(s):
        key=(f,sha256(line.strip().encode()).hexdigest())
        if spots[key]>0:
            s[i]=line[:len(line)-len(line.lstrip())]+'automatic '+line.lstrip()
            spots[key]-=1
    p.write_text(''.join(s))
assert not +spots
