"""Bypass IP readiness only. Retain branch classes, rename and register capacity."""
from build import d,work,od,names,sha
from monitor import out as monitor,once
import os,subprocess,difflib
from pathlib import Path
out=work/'ip'
def build():
    out.mkdir(exist_ok=True)
    body=(monitor/'ooo_cpu.cc').read_text()
    x='''  for (auto& src_reg : instr.source_registers) {
    // rename source register
    src_reg = reg_allocator.rename_src_register(src_reg);
  }'''
    s=once(body,x,'''  std::size_t kept=0;
  for (auto src_reg : instr.source_registers) {
    const auto physical=reg_allocator.rename_src_register(src_reg);
    if (src_reg != champsim::REG_INSTRUCTION_POINTER) {
      instr.source_registers[kept++]=physical;
    }
  }
  instr.source_registers.resize(kept);''')
    p=out/'ooo_cpu.cc'
    p.write_text(s)
    Path(__file__).with_suffix('.diff').write_text(''.join(difflib.unified_diff(body.splitlines(True),s.splitlines(True),'monitor/ooo_cpu.cc','ip/ooo_cpu.cc')))
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++')
    subprocess.run([cxx,'-O3','-std=c++17','-I'+str(monitor),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',p,'-o',out/'cpu.o'],cwd=d,check=True)
    objs=sorted(od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(od/'src_ooo_cpu.cc.o')]=out/'cpu.o'
    objs[objs.index(od/'src_generated_environment.cc.o')]=monitor/'generated_environment.o'
    for name in names:
        subprocess.run([cxx,*objs,od/(name+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/name],cwd=d,check=True)
        print(name,sha(out/name))
if __name__=='__main__':build()
