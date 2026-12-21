"""Relink an observer to the fixed model in private scratch, with no RTL changes."""
from pathlib import Path
import sys,csv,subprocess,tempfile,hashlib,tarfile,os,resource
if not __debug__:raise RuntimeError("Assertions required")
here=Path(__file__).resolve().parent
rsd=here.parents[1]
engine,batch=map(lambda p:Path(p).resolve(),sys.argv[1:3])
chosen=['smaz','quadsort','tinyregex']
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for line in (rsd/'horizon/speculation/observed.sha256').read_text().splitlines():
    sha,p=line.split()
    assert digest(engine/p)==sha,p
rows={r['program']:r for r in csv.DictReader((rsd/'tc/cross/apps/manifest.csv').open())}
obj=engine/'obj_dir'
ver=Path((obj/'VTop.mk').read_text().split('VERILATOR_ROOT = ',1)[1].splitlines()[0])/'include'
orig=(engine/'sim/study.cpp').read_text()
for a,b in [('int main(', '#include "census.hpp"\nint main('),('dut->final();','younger::finish();dut->final();'),('cycles++;tick();','unsigned prior=at; cycles++;tick();younger::observe(dut->Top->soc->core,prior);')]:
    assert orig.count(a)==1
    orig=orig.replace(a,b)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
with tempfile.TemporaryDirectory(dir=here) as tmp:
    w=Path(tmp)
    (w/'observe.cpp').write_text(orig)
    cmd=['c++','-O2','-std=c++17','-I',here,'-I',obj,'-I',ver,'-I',ver/'vltstd',w/'observe.cpp',obj/'verilated.o',obj/'verilated_dpi.o',obj/'verilated_threads.o',obj/'VTop__ALL.a','-pthread','-o',w/'observe']
    if sys.platform=='darwin':cmd+=['-Wl,-U,__Z15vl_time_stamp64v,-U,__Z13sc_time_stampv,-U,_vlog_startup_routines']
    subprocess.run(cmd,check=True,cwd=w,env=dict(os.environ,TMPDIR=str(w)))
    for p in chosen:
        rom=batch/(p+'.hex');trace=batch/(p+'.trace')
        assert digest(rom)==rows[p]['hex_sha256'] and digest(trace)==rows[p]['trace_sha256']
        print('Running',p,flush=True)
        with (w/(p+'.log')).open('wb') as f:
            subprocess.run([w/'observe',trace,'+ROM='+str(rom),'+loop_rule=1','+window=0'],stdout=f,cwd=w,check=True,timeout=300)
    evidence=here/'census.tar.xz'
    if '--emit' in sys.argv:
        with tarfile.open(evidence,'w:xz',preset=2) as out:
            for p in chosen:out.add(w/(p+'.log'),arcname=p+'.log')
    with tarfile.open(evidence) as t:
        for p in chosen:assert t.extractfile(p+'.log').read()==(w/(p+'.log')).read_bytes()
