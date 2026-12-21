"""Relink only a copied checker using the previously compiled model and Verilator objects."""
import argparse
from pathlib import Path
import shutil
import subprocess as sp
from phases import ENTRY, HERE, records
from verify import digest

if not __debug__:
    raise RuntimeError('Enable assertions')
ARMS=('matched','ordinary','native')

def checker(root):
    base=(root/'sim/study.cpp').read_text()
    expected=(HERE.parents[1]/'second/core/study.cpp').read_text().replace('cycles<10000000','cycles<30000000')
    assert base==expected
    edits=[
        ('static Profile sites[16384];','static Profile sites[16384];\n#include "retirement.hpp"'),
        ('    ++at;','    observe_region(q,taken,target);\n    ++at;'),
        ('    Event q; while(','    start_regions();\n    Event q; while('),
        ('    return (error || at!=events.size())?1:0;',
         '    if (!error && at==events.size()) report_regions();\n    return (error || at!=events.size())?1:0;'),
    ]
    for old,new in edits:
        assert base.count(old)==1
        base=base.replace(old,new)
    return base

def relink(root,dest):
    base=checker(root)
    sim=dest/'sim'
    obj=dest/'obj_dir'
    sim.mkdir(parents=True)
    obj.mkdir()
    (sim/'study.cpp').write_text(base)
    shutil.copyfile(HERE/'retirement.hpp',sim/'retirement.hpp')
    frozen=['VTop__ALL.a','verilated.o','verilated_dpi.o','verilated_threads.o']
    for f in frozen+['VTop.mk','VTop_classes.mk','VTop.h']:
        shutil.copyfile(root/'obj_dir'/f,obj/f)
    args=['make','-j1','-f','VTop.mk']
    for f in frozen:
        args.extend(['-o',f])
    sp.run([*args,'VTop'],cwd=obj,check=True)
    for f in frozen:
        assert digest((obj/f).read_bytes())==digest((root/'obj_dir'/f).read_bytes())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('builds','apps','out'): ap.add_argument(k,type=Path)
    ap.add_argument('--arms',nargs='+',choices=ARMS,default=ARMS)
    a=ap.parse_args()
    a.out.mkdir(exist_ok=True)
    for arm in a.arms:
        relink(a.builds/arm,a.out/arm)
    for p,keys in ENTRY.items():
        elf=a.apps/'work'/(p+'.elf')
        assert digest(elf.read_bytes())==records('elf')[p]['elf_sha256']
        names={row[2]:int(row[0],16) for line in sp.check_output(['riscv64-elf-nm',elf],text=True).splitlines()
               if len(row:=line.split())==3}
        lines=''.join(str(names[k])+'\n' for k in ('benchmark_body',*keys))
        path=a.out/(p+'.entries')
        if path.exists():
            assert path.read_text()==lines
        else:
            path.write_text(lines)

if __name__=='__main__':
    main()
