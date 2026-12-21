"""Extend the earlier seven-map experiment by two variants in a scratch directory."""
from pathlib import Path
import shutil
import subprocess as sp
import sys
from hashlib import sha256
HERE=Path(__file__).resolve().parent
QC=HERE.parent/'quantcost'
sys.path.insert(0,str(QC))
import build
import report
assert build.HERE==QC
assert report.JOBS is build.JOBS
TH=HERE.parent/'thresholdcost'
JOBS=build.JOBS+['threshold','spread','complete']
PATCH=HERE.parent/'spread/patch.py'
PIN='d2ef0cb99fbddeab5564ac8fcba28876ee55e28c2b0319c769f6aa94d3321adf'


def make_map():
    build.setup()
    build.extract(Path(sys.argv[1]).resolve())
    source=Path('literal.sv').read_text()
    old=(QC/'views.svh').read_text()
    assert source.count(old)==1
    fixed=source.replace(old,(TH/'threshold.svh').read_text())
    assert fixed.count('tc_literal(')==2
    Path('threshold.sv').write_text(fixed.replace('tc_literal(','tc_threshold('))
    spread=source.replace('tc_literal(IN_', 'tc_spread(IN_')
    assert spread.count('tc_spread(')==2
    spread=spread.replace(old,old+(HERE/'spread.svh').read_text())
    Path('spread.sv').write_text(spread)
    start=spread.rindex('end',0,spread.index('for(genvar i=0;i<5;i=i+1) begin : key'))
    complete=spread[:start]+(HERE/'complete.svh').read_text()+spread[start:]
    Path('complete.sv').write_text(complete)
    build.JOBS[:]=JOBS
    build.map_all()


def prove():
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    p=Path('patched/src/TagePredictor.sv')
    p.parent.mkdir(parents=True)
    shutil.copyfile('slice/src/TagePredictor.sv',p)
    sp.run([sys.executable,'-B',PATCH,p.parents[1]],check=True)
    s=p.read_text()
    # Extract the whole simulator bank loop with both read/write ports and a free mode bit.
    src=Path('cone.sv').read_text()
    beg='function automatic logic [31:0] tc_project32'
    views='wire [63:0] tc_pred_view'
    banks=s[s.index(views):s.index('reg[7:0] random;')]
    init='integer hist_bits = (BASE * (FACTOR ** i));'
    assert banks.count(init)==1 and banks.count('% hist_bits')==2
    banks=banks.replace(init,'').replace('% hist_bits','% (BASE * (FACTOR ** i))')
    sim=(src[:src.index(beg)]+s[s.index(beg):s.index(views)]
        +src[src.index('BHist_t recHistory;'):src.index(views)]
        +banks+src[src.index('for(genvar i=0;i<5;i=i+1) begin : key'):])
    sim=sim.replace('module cone','module sim').replace('always_comb','always @*')
    sim=sim.replace('input wire [19:0] ctl,','input wire [19:0] ctl, input wire tc_complete,')
    sim=sim.replace('tc_short_enabled = (MODE==2 || MODE==3)','tc_short_enabled = 1')
    sim=sim.replace('tc_local = (MODE==3)','tc_local = 1')
    assert sim.count('tc_complete')==2 and sim.count('tc_local = 1')==1
    Path('sim.sv').write_text(sim)
    for file in ['oracle.svh','views.svh']:
        shutil.copyfile(QC/file,file)
    shutil.copyfile(build.ENC/'project.svh','project.svh')
    for file in ['spread.svh','complete.svh','replace.svh','direct.sv','check.sv','family.sv','compare.sv']:
        shutil.copyfile(HERE/file,file)
    script=[]
    for name in JOBS+['resized']:
        script.append(f'''log ==== gates_{name} ====
{build.source('complete' if name=='resized' else name)}
read_verilog cells.v {name}.v
proc; opt
miter -equiv -flatten cone mapped_{name} test
prep -top test -flatten
opt -full
sat -verify -prove trigger 0
design -reset''')
    for name,files in [('direct','direct.sv'),('family','family.sv'),
                       ('check','cells.v raw.v spread.v complete.v check.sv'),
                       ('compare','cells.v spread.v complete.v sim.sv compare.sv')]:
        script.append(f'''log ==== {name} ====
read_verilog -sv {files}
prep -top {name} -flatten
opt -full
check -assert
sat -verify -prove bad 0 -show-inputs
design -reset''')
    log=build.run_ys('proof',script)
    assert log.count('SAT proof finished - no model found: SUCCESS!')==len(script)


if __name__=='__main__':
    assert len(sys.argv)==2
    make_map()
    sp.run([sys.executable,'-B',HERE/'repair.py'],check=True)
    prove()
