"""Extend the earlier six-map experiment by one fixed control in a scratch directory."""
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
JOBS=build.JOBS+['threshold']
PATCH=HERE.parent/'threshold/patch.py'
PIN='b5df3c4bf8ce49c3966d7870e79c2440ecb2b3cc97961172683a8879f58fd29d'


def make_map():
    build.setup()
    build.extract(Path(sys.argv[1]).resolve())
    source=Path('literal.sv').read_text()
    old=(QC/'views.svh').read_text()
    assert source.count(old)==1
    source=source.replace(old,(HERE/'threshold.svh').read_text())
    assert source.count('tc_literal(')==2
    Path('threshold.sv').write_text(source.replace('tc_literal(','tc_threshold('))
    build.JOBS[:]=JOBS
    build.map_all()


def prove():
    assert sha256(PATCH.read_bytes()).hexdigest()==PIN
    p=Path('patched/src/TagePredictor.sv')
    p.parent.mkdir(parents=True)
    shutil.copyfile('slice/src/TagePredictor.sv',p)
    sp.run([sys.executable,'-B',PATCH,p.parents[1]],check=True)
    s=p.read_text()
    for port in ['IN_predHistory','IN_writeHistory']:
        expr=f'tc_project32({{tc_local ? ~{port}[3] : {port}[63],{port}[62:0]}})'
        assert s.count(expr)==1
    start=s.index('function automatic logic [31:0] tc_project32')
    end=s.index('endfunction',start)+len('endfunction')
    Path('sim.svh').write_text(s[start:end]+'\n')
    shutil.copyfile(QC/'oracle.svh','oracle.svh')
    for file in ['threshold.svh','direct.sv','check.sv']:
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
    for name,files in [('direct','direct.sv'),('check','cells.v raw.v threshold.v check.sv')]:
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
