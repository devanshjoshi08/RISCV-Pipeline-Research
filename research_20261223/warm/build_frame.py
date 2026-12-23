from build_warm import F,root,d,od,out,names,monitor,once,sha
import os,subprocess
def build():
    dst=out/'frames';dst.mkdir(exist_ok=True)
    frame='#include "frames.hh"\n'
    s=frame+(d/'src/vmem.cc').read_text()
    x='''  // this vpage doesn't yet have a ppage mapping
  if (fault) {'''
    s=once(s,x,x+'''
    assert(cpu_num==0&&PAGE_SIZE==4096);
    ppage->second=champsim::page_number{frames::log().choose(0,vaddr.to<uint64_t>(),ppage->second.to<uint64_t>())};''')
    x="""  // this PTE doesn't yet have a mapping
  if (fault) {"""
    s=once(s,x,x+'''
    assert(cpu_num==0&&level>0&&PAGE_SIZE==4096);
    auto base_address=ppage->second.to<uint64_t>();
    assert((base_address%PAGE_SIZE)==0);
    auto mapped=frames::log().choose(unsigned(level),std::get<2>(ppage->first).to<uint64_t>(),base_address/PAGE_SIZE);
    ppage->second=champsim::address{mapped*PAGE_SIZE};''')
    (dst/'vmem.cc').write_text(s)
    x='long O3_CPU::operate()\n{'
    body=frame+once((out/'ooo_cpu.cc').read_text(),x,x+'''
  frames::fast=warmup;
  frames::cycle=current_time.time_since_epoch()/clock_period;''')
    (dst/'ooo_cpu.cc').write_text(body)
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++')
    objs=sorted(od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(od/'src_generated_environment.cc.o')]=monitor/'generated_environment.o'
    for stem in ['vmem','ooo_cpu']:
        obj=dst/(stem+'.o')
        subprocess.run([cxx,'-O3','-std=c++17','-I'+str(F),'-I'+str(monitor),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',dst/(stem+'.cc'),'-o',obj],cwd=d,check=True)
        objs[objs.index(od/('src_'+stem+'.cc.o'))]=obj
    for cfg in names:
        subprocess.run([cxx,*objs,od/(cfg+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',dst/cfg],cwd=d,check=True)
        print(cfg,sha(dst/cfg))
if __name__=='__main__':build()
