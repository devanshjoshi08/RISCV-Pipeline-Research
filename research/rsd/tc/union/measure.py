"""Cost of the actual serial family relative to the mapped E24 controller."""
import os,sys,shutil,subprocess,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
syn=here.parents[1]/'synthesis'
sys.path.insert(0,str(syn))
import whole
src=Path(sys.argv[1]).resolve()
d=Path(sys.argv[2]).resolve();d.mkdir()
assert __debug__
for name in ['cells.lib','cells.lef','constraints','table_fixed.json','table_fixed.log','raw_serial.log','phase_split.log','raw_serial.json','phase_split.json','ahead.sv','phase.svh','advance.svh']:
    shutil.copyfile(src/name,d/name)
shutil.copyfile(here/'../run/union.svh',d/'union.svh')
shutil.copyfile(here/'../run/split12.sv',d/'split12.sv')
os.chdir(d)
def mapper(design,shell,read):
    Path('control.sv').write_text(shell)
    txt=(src/'phase_split.ys').read_text().replace('ahead.sv split30.sv shell.sv',read+' control.sv').replace('phase_split',design)
    Path(design+'.ys').write_text(txt)
    with open(design+'.log','w') as f:
        subprocess.run([os.environ.get('YOSYS','yosys'),'-Q','-s',design+'.ys'],stdout=f,stderr=subprocess.STDOUT,check=True)
old=(syn/'shell.sv').read_text()
mapper('split12',old.replace('30,22,2,','30,22,12,'),'ahead.sv split12.sv')
start,end=old.index('    generate'),old.index('    wire [29:0] repaired')
for style,body in [
('serial','''    wire [29:0] mid=en[0]?tc_next(history_q,y[0],8064):history_q;
    assign predicted=(en[1] && !(en[0] && y[0]))?tc_next(mid,y[1],8064):mid;
'''),
('early','''    wire [29:0] h0=tc_next(history_q,0,8064);
    wire [29:0] h1=tc_next(history_q,1,8064);
    wire [29:0] h00=tc_next(h0,0,8064);
    wire [29:0] h01=tc_next(h0,1,8064);
    select5 #(30) pick(history_q,h0,h1,h00,h01,y[0],y[1],en[0],en[1],predicted);
''')]:
    shell=(old[:start]+body+old[end:]).replace('phase.svh','union.svh').replace('phase_next(checkpoint,exec_taken[i],30,22,2,(NET>=2)?1:0)','tc_next(checkpoint,exec_taken[i],8064)')
    assert 'phase_next' not in shell
    mapper('family_'+style,shell,'ahead.sv')
whole.TYPES=('raw_serial','phase_split','split12','family_serial','family_early')
import importlib.util
spec=importlib.util.spec_from_file_location("tc_repair",here/"repair.py")
impl=importlib.util.module_from_spec(spec)
spec.loader.exec_module(impl)
cost=impl.cost
cost()
for name in whole.TYPES:print(name,hashlib.sha256(Path(name+'.json').read_bytes()).hexdigest())
