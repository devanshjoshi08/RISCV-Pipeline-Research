from pathlib import Path
import sys,os,hashlib,subprocess
root=Path(sys.argv[1]).resolve()
work=Path(sys.argv[2]).resolve()
work.mkdir(exist_ok=True)
for line in Path(__file__).parents[2].joinpath('horizon/speculation/observed.sha256').read_text().splitlines():
    sha,path=line.split()
    if path.startswith(('src/','obj_dir/')):
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==sha,path
obj=root/'obj_dir'
ver=Path((obj/'VTop.mk').read_text().split('VERILATOR_ROOT = ',1)[1].splitlines()[0])/'include'
orig=(root/'sim/study.cpp').read_text()
assert hashlib.sha256(orig.encode()).hexdigest()=='18e6634df3a1dcac3bc255ae10a0ade7a535cc497c8c13ffc81fccc3894c8fb7'
orig=orig.replace('int main(', '#include "probe.hpp"\nint main(').replace('dut->final();','observed::finish();dut->final();').replace('cycles++;tick();','unsigned prev=at; cycles++;tick();observed::see(dut->Top->soc->core,prev);')
(work/'observe.cpp').write_text(orig)
cmd=['c++','-O1','-std=c++17','-I',Path(__file__).resolve().parent,'-I',obj,'-I',ver,'-I',ver/'vltstd',work/'observe.cpp',obj/'verilated.o',obj/'verilated_dpi.o',obj/'verilated_threads.o',obj/'VTop__ALL.a','-pthread','-o',work/'observe']
if sys.platform=='darwin':cmd+=['-Wl,-U,__Z15vl_time_stamp64v,-U,__Z13sc_time_stampv,-U,_vlog_startup_routines']
subprocess.run(cmd,check=True,cwd=work,env=dict(os.environ,TMPDIR=str(work)))
