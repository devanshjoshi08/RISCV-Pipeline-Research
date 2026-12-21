"""Run in fresh scratch, one Yosys process. Each candidate maps independently."""
from pathlib import Path
import sys, os, shutil, subprocess
src=Path(__file__).resolve().parent
syn=src.parents[2]/'synthesis'
sys.path.insert(0,str(syn))
from run import DIGEST,LIBRARY,digest
from audit import EXPECTED,SOURCE
for f,url,key in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
    if not Path(f).is_file():
        subprocess.run(['curl','-fsSL','--retry','3',url,'-o',f],check=True)
    assert digest(f)==key
for f in (src/'detect.sv',src/'invariant.sv',syn/'phase.svh'):
    shutil.copyfile(f,f.name)
Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
commands=['read_verilog -sv detect.sv invariant.sv','prep -top invariant -flatten','sat -verify -prove bad 0','design -reset',
          'read_liberty -ignore_miss_func -ignore_miss_dir cells.lib','write_verilog -noattr cells.v','design -reset']
# Equivalent Boolean text to test dependence on ABC rewriting.
rtl=Path('detect.sv').read_text()
Path('alternate.sv').write_text(rtl.replace(
    '(low && (marker || upper)) : (h[28:12]==h[16:0])',
    '((low && marker) || (h[28:12]==h[16:0])) : (low && upper)'))
assert Path('alternate.sv').read_text()!=rtl
for stage,name in enumerate(['match','exit','control','baseline']):
    for index,arm in enumerate(['raw','p12','rawfactored','p12literal']):
        enc=index%2
        if stage==3 and index: continue
        label=arm+'_'+name
        setup=f'read_verilog -sv detect.sv\nchparam -set STAGE {stage} -set ENCODED {enc} detector'
        rtlsetup=setup if index<2 else setup.replace('detect.sv','alternate.sv')
        commands.append(f'''log ==== {label} ====
{rtlsetup}
synth -top detector -noabc
abc -liberty cells.lib -constr constraints
clean
read_liberty -lib -ignore_miss_func -ignore_miss_dir cells.lib
check -assert
stat -liberty cells.lib
write_json {label}.json
rename detector mapped
write_verilog -noattr {label}.v
design -reset
{setup}
read_verilog cells.v {label}.v
miter -equiv -flatten detector mapped test
prep -top test -flatten
sat -verify -prove trigger 0
design -reset''')
Path('map.ys').write_text('\n'.join(commands)+'\n')
with Path('mapping.log').open('w') as log:
    subprocess.run([os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s','map.ys'],stdout=log,stderr=subprocess.STDOUT,check=True)
