"""Use official model and configs. Restrict arch-name queries to unscheduled instructions."""
from build import root,d,work,od,names,sha
import os,subprocess
out=work/'guard'
def guard():
    p=d/'src/ooo_cpu.cc'
    assert sha(p)=='4601846779f1336855036dce2ab90bb9aee5d17afbbc3a5d976ed8652520a25b'
    text=p.read_text()
    lo=text.index('    // if there aren\'t enough physical registers')
    hi=text.index('    if (!rob_it->scheduled && rob_it->ready_time',lo)
    code=text[lo:hi]
    assert code.count('isAllocated')==1 and code.count('break;')==1
    text=text[:lo]+'    if (!rob_it->scheduled) {\n'+''.join('  '+line for line in code.splitlines(keepends=True))+'    }\n'+text[hi:]
    out.mkdir(exist_ok=True)
    source=out/'ooo_cpu.cc';source.write_text(text)
    diff=subprocess.run(['diff','-u','-L','original/src/ooo_cpu.cc','-L','guard/src/ooo_cpu.cc',p,source],capture_output=True)
    assert diff.returncode==1
    patch=root/'correction/unscheduled.diff'
    if patch.exists():assert diff.stdout==patch.read_bytes()
    else:patch.write_bytes(diff.stdout)
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew');cxx=os.getenv('CXX','c++')
    obj=out/'ooo_cpu.o'
    subprocess.run([cxx,'-O3','-std=c++17','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',source,'-o',obj],cwd=d,check=True)
    objs=sorted(od.glob('*.cc.o'))
    assert len(objs)==39 and (od/'src_ooo_cpu.cc.o')in objs
    objs[objs.index(od/'src_ooo_cpu.cc.o')]=obj
    for name in names:
        subprocess.run([cxx,*objs,od/(name+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/name],cwd=d,check=True)
        print(name,sha(out/name))
if __name__=='__main__':guard()
