"""Synthesize RSD feedback and the shared unmodified E24 table as separate units."""
import os
from pathlib import Path
import shutil
import sys
import subprocess as sp

sys.dont_write_bytecode=True
from run import HERE,LIBRARY,DIGEST,digest,run
from audit import SOURCE,EXPECTED
TYPES=('raw_serial','raw_early','phase_serial','phase_early','phase_split')


def main(work,skiptable):
    work.mkdir(exist_ok=True)
    os.chdir(work)
    yosys=os.environ.get('YOSYS','yowasp-yosys')
    shared=[HERE/'ahead.sv',HERE/'split30.sv',HERE/'phase.svh',HERE/'shell.sv',
            HERE.parent/'e22/advance.svh']
    tablefiles=[HERE/'table.ys',HERE/'gate_oracle.cpp',HERE/'gate_check.sv',
                HERE.parent/'e24/Table.sv',HERE.parent/'compact/tage.hpp']
    for file in shared+tablefiles:
        if skiptable and file in tablefiles:
            assert digest(file)==digest(file.name)
        else:
            shutil.copyfile(file,file.name)
    for file,url,sha in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
        if not Path(file).exists():
            sp.run(['curl','-fLsS','--retry','3',url,'-o',file],check=True)
        assert digest(file)==sha
    Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
    if not skiptable:
        run(yosys,'-Q','-s','table.ys',log='table.log')
        run(yosys,'-Q','-p','read_liberty -ignore_miss_func -ignore_miss_dir cells.lib; write_verilog -noattr cells.v',
            log='cells.log')
        run(os.environ.get('CXX','c++'),'-O2','-std=c++17','gate_oracle.cpp','-o','gate_oracle',log='gate-build.log')
        run('./gate_oracle',log='vectors.txt')
        run('iverilog','-g2012','-s','gate_check','-o','gate_check','gate_check.sv','table.v','cells.v',log='iv.log')
        run('vvp','gate_check',log='gate.log')
    assert 'PASS 2048 cycles and 4096 mapped predictions' in Path('gate.log').read_text()
    for net,name in enumerate(TYPES):
        script=Path(name+'.ys')
        script.write_text(f"""read_verilog -sv ahead.sv split30.sv shell.sv
chparam -set NET {net} shell
synth -top shell -noabc
check -assert
dfflibmap -liberty cells.lib
abc -liberty cells.lib -constr constraints
clean
flatten -noscopeinfo
clean
stat -liberty cells.lib
write_json {name}.json
write_verilog -noattr {name}.v
""")
        run(yosys,'-Q','-s',script,log=name+'.log')
        print(name,'mapped',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    main(Path(sys.argv[1]).resolve(),'--reuse-table' in sys.argv)
