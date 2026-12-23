from pathlib import Path
s=Path('m5reserve.cc').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b)
sub('using U=uint64_t;',r'''using U=uint64_t;
// Timing diagnostic only. XNU libsyscall/os/tsd.h describes low 12+8 bits on arm64.
// These are implementation details. Ignore the diagnostic on other kernels.
static unsigned idbits(){
 U reg;asm volatile("mrs %0, TPIDR_EL0":"=r"(reg)::"memory");return reg&0xfffffu;
}
alignas(128) unsigned rx[2];''')
sub('kind,adds,ns','kind,adds,ns,tx0,tx1,rx0,rx1')
sub('          U got=','          rx[0]=idbits();U got=')
sub('          U expected=','          rx[1]=idbits();U expected=')
sub('       start.store(a,','       unsigned begin=idbits();start.store(a,')
sub('       while(stop.load','       unsigned end=idbits();while(stop.load')
sub('%.6f\\n",r,base*8,j.k,steps[j.t],elapsed);','%.6f,%u,%u,%u,%u\\n",r,base*8,j.k,steps[j.t],elapsed,begin,end,rx[0],rx[1]);')
Path('m5reserve_id.cc').write_text(s)

