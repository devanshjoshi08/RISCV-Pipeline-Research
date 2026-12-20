"""Check all five flat mapped history controllers against the same mapped table."""
from pathlib import Path
import os
import sys
import shutil
sys.dont_write_bytecode=True
from run import run,digest,HERE
from shell import TYPES


def main(work):
    os.chdir(work)
    for file in (HERE/'system_oracle.cpp',HERE/'system_check.sv',HERE.parent/'e23/phase.hpp'):
        shutil.copyfile(file,file.name)
    run(os.environ.get('CXX','c++'),'-O2','-std=c++17','system_oracle.cpp','-o','system_oracle',log='system-build.log')
    with open('full_evidence.txt','w') as f:
        for name in ('Table.sv','tage.hpp','phase.hpp','phase.svh','shell.sv','split30.sv','ahead.sv','table.v','table_fixed.v'):
            print(name,digest(name),file=f)
        for name in ('gate.log','fixed.log'):
            print(name,Path(name).read_text().splitlines()[0],file=f)
        for name in TYPES:
            run('./system_oracle','0' if name.startswith('raw') else '1',log='system.txt')
            run('iverilog','-g2012','-s','system_check','-o','system_check','system_check.sv',
                'table_fixed.v',name+'.v','cells.v',log=name+'.compile')
            run('vvp','system_check',log=name+'.test')
            result=Path(name+'.test').read_text().splitlines()[0]
            assert 'PASS 1024 mapped whole-block transitions' in result
            print(name,digest(name+'.v'),result,file=f,flush=True)
            print(name,result,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    main(Path(sys.argv[1]).resolve())
