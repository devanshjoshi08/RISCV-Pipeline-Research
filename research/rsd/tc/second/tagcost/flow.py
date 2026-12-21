"""Extend the earlier six-map experiment by the two-tag variant in a scratch directory."""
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
SP=HERE.parent/'spreadcost'
JOBS=build.JOBS+['tag']
PATCH=HERE.parent/'tag/patch.py'
PIN='c5f93d7faee64375c3a9c2a8e1b8f494bd9791070499da559d337a812b8a8551'


def make_map():
    build.setup()
    build.extract(Path(sys.argv[1]).resolve())
    source=Path('literal.sv').read_text()
    start=source.rindex('end',0,source.index('for(genvar i=0;i<5;i=i+1) begin : key'))
    Path('tag.sv').write_text(source[:start]+(HERE/'tag.svh').read_text()+source[start:])
    build.JOBS[:]=JOBS
    build.map_all()


def prove():
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    p=Path('patched/src/TagePredictor.sv')
    shutil.copytree('slice','patched')
    sp.run([sys.executable,'-B',PATCH,p.parents[1]],check=True)
    s=p.read_text()
    # Extract the whole simulator bank loop with both read/write ports and static local mode.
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
    sim=sim.replace('typedef logic [63:0] BHist_t;', 'typedef logic [63:0] BHist_t; localparam tc_quant=0;')
    sim=sim.replace('tc_short_enabled = (MODE==2 || MODE==3)','tc_short_enabled = 1')
    sim=sim.replace('tc_local = (MODE==3)','tc_local = 1')
    assert sim.count('tc_quant')==2 and sim.count('tc_local = 1')==1
    assert '$display(\"TAGPAIR\")' in s
    Path('sim.sv').write_text(sim)
    shutil.copyfile(QC/'oracle.svh','oracle.svh')
    for file in ['tag.svh','check.sv','family.sv','compare.sv']:
        shutil.copyfile(HERE/file,file)
    script=[]
    for name in JOBS:
        script.append(f'''log ==== gates_{name} ====
{build.source(name)}
read_verilog cells.v {name}.v
proc; opt
miter -equiv -flatten cone mapped_{name} test
prep -top test -flatten
opt -full
sat -verify -prove trigger 0
design -reset''')
    for name,files in [('family','family.sv'),
                       ('check','cells.v raw.v literal.v tag.v check.sv'),
                       ('compare','cells.v tag.v sim.sv compare.sv')]:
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
    prove()
