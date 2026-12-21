"""Exhaustively compare each mapped circuit to the originating SV slice."""
from pathlib import Path
import os,subprocess
commands=[]
for i,name in enumerate(['raw','long','joint','projection','append','project','stride','code','shuffled']):
    mod='cone' if i<4 else name if i<6 else 'fold_'+name
    commands.extend(['log ==== '+name+' ====','read_verilog -sv '+('cone.sv' if i<4 else 'blocks.sv' if i<6 else mod+'.sv')])
    if i<4: commands.append(f'chparam -set MODE {i} cone')
    # Lower processes before flattening both sides of the miter.
    commands.append(f'''read_verilog cells.v {name}.v
proc; opt
miter -equiv -flatten {mod} mapped_{name} test
prep -top test -flatten
opt -full
sat -verify -prove trigger 0
design -reset''')
Path('gates.ys').write_text('\n'.join(commands)+'\n')
with Path('gates.log').open('w') as out:
    subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','gates.ys'],check=True,stdout=out,stderr=subprocess.STDOUT)
assert Path('gates.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==9
