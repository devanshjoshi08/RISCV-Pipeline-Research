"""Observe existing native trials without changing their training rules."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess as sp,re,shutil,csv
if not __debug__: raise SystemExit('Enable checks')
core,base,out=[Path(x).resolve() for x in sys.argv[1:]]
out.mkdir(exist_ok=False)
def capture(h):
    src=base/f'sort_24_{h}_0'
    d=out/str(h)
    d.mkdir()
    shutil.copyfile(src/'code.hex',d/'code.hex')
    with (d/'sim.log').open('w') as f:
        sp.run([core/'Processor/Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={h}','+MAX_TEST_CYCLES=8000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=core/'Processor/Src',stdout=f,stderr=sp.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    assert (d/'reg.out.hex').read_bytes()==(src/'reg.out.hex').read_bytes()
    def summary(log):
        return [s for s in log.splitlines() if s.startswith(('Num of','Elapsed cycles:','Simulation result:','MARKER','UPDATES'))]
    assert summary(log)==summary((src/'sim.log').read_text())
    evts=[l for l in log.splitlines() if l.startswith(('EV ','REQUEST','APPLIED','MARKER','Num of','Elapsed cycles:','Simulation result:'))]
    (out/f'events{h}.txt').write_text('\n'.join(evts)+'\n')
    a=[l for l in evts if l.startswith('APPLIED')]
    assert a==[l for l in (Path(__file__).parent/'E1'/f'sort_{h}_native.txt').read_text().splitlines() if l.startswith('APPLIED')]
    violations=[l for l in evts if l.startswith('EV ') and l.split()[2]=='S' and l.split()[7]=='1']
    assert [int(t.split()[1])+1 for t in violations]==[int(t.split()[1]) for t in a]
    print('PASS',h,*violations,sep='\n',flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(capture,[6,10]))
