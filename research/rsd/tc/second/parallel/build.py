"""Transform the already extracted reference logic. Run only in fresh scratch."""
import sys,subprocess,os
from pathlib import Path
here=Path(__file__).resolve().parent
enc=here.parent/'encoding'
def run(script,*args):
    subprocess.run([sys.executable,'-B',str(enc/script),*args],check=True)
run('extract.py',sys.argv[1])
ref=Path('cone.sv').read_text()
Path('reference.sv').write_text(ref.replace('module cone ','module gold '))
s=ref[:ref.index('BHist_t recHistory;')]+'\n'.join((here/f).read_text() for f in ['dual.svh','look.svh','control.svh'])+ref[ref.index('assign updated = lookupHistory;'):]
for port,key in [('IN_predHistory','short_read'),('IN_writeHistory','short_write')]:
    old='tc_project32({tc_local ? ~'+port+'[3] : '+port+'[63],'+port+'[62:0]})'
    assert s.count(old)==1
    s=s.replace(old,key)
Path('cone.sv').write_text(s)
checks=[]
for kind in ['rtl','mapped']:
    for mode,name in [(0,'raw'),(1,'long'),(2,'joint')]:
        builder=f'read_verilog -sv cone.sv\nchparam -set MODE {mode} cone' if kind=='rtl' else f'read_verilog cells.v {name}.v\nrename mapped_{name} cone'
        checks.append(f'''log ==== {kind} {name} ====
read_verilog -sv reference.sv
chparam -set MODE {mode} gold
{builder}
proc; opt
miter -equiv -flatten gold cone test
prep -top test -flatten
opt -full
sat -verify -prove trigger 0
design -reset''')
Path('equiv.ys').write_text('\n'.join(checks)+'\n')
run('map.py','--parallel')
run('paths.py','--parallel')
with open('equiv.log','w') as f:
    subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','equiv.ys'],stdout=f,stderr=subprocess.STDOUT,check=True)
assert Path('equiv.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==6
