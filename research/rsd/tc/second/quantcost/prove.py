"""Gate equivalence and independent pre- and post-hash functional checks."""
from pathlib import Path
import shutil
from build import HERE,ENC,JOBS,run_ys,source

for file in ['oracle.svh','views.svh','direct.sv','check.sv']:
    shutil.copyfile(HERE/file,file)
shutil.copyfile(ENC/'project.svh','project.svh')
commands=[]
for name in JOBS:
    commands.append(f'''log ==== gates_{name} ====
{source(name)}
read_verilog cells.v {name}.v
proc; opt
miter -equiv -flatten cone mapped_{name} test
prep -top test -flatten
opt -full
sat -verify -prove trigger 0
design -reset''')
for name,files in [('direct','direct.sv'),('check','cells.v raw.v literal.v quantized.v check.sv')]:
    commands.append(f'''log ==== {name} ====
read_verilog -sv {files}
prep -top {name} -flatten
opt -full
check -assert
sat -verify -prove bad 0 -show-inputs
design -reset''')
log=run_ys('proof',commands)
assert log.count('SAT proof finished - no model found: SUCCESS!')==len(commands)
