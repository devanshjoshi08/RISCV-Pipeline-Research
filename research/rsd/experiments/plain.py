"""Validate the standalone gate against the instrumented design, stock 10-bit gshare."""
from pathlib import Path
import sys,subprocess as sp,shutil,csv,re
from concurrent.futures import ThreadPoolExecutor
if not __debug__: raise SystemExit('Enable checks')
core,r24,suite,out=[Path(x).resolve() for x in sys.argv[1:5]]
control=Path(sys.argv[5]) if len(sys.argv)>5 else Path(__file__).parent/'E8'
out.mkdir(exist_ok=True)
def measure(name):
    src=r24/'sort_24_10_0' if name=='sort' else suite/(name+'_10_0')
    case=out/name
    if not case.exists():
        case.mkdir()
        shutil.copyfile(src/'code.hex',case/'code.hex')
        with (case/'sim.log').open('w') as f:
            sp.run([core/'Processor/Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={case}','+MAX_TEST_CYCLES=9000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=core/'Processor/Src',stdout=f,stderr=sp.STDOUT,check=True)
    assert (src/'code.hex').read_bytes()==(case/'code.hex').read_bytes()
    assert (src/'reg.out.hex').read_bytes()==(case/'reg.out.hex').read_bytes()
    log=(case/'sim.log').read_text()
    assert 'Simulation result: pc_goal' in log
    return name,[l for l in log.splitlines() if l.startswith(('Num of ','Elapsed cycles:','Simulation result:'))]
with ThreadPoolExecutor(2) as pool:
    data=list(pool.map(measure,['sort','edn','matmult-int','statemate','sglib-combined','huffbench']))
for name,lines in data:
    expected=(control/(name+'_10_selective.txt')).read_text().splitlines()
    assert lines==[s for s in expected if s.startswith(('Num of ','Elapsed cycles:','Simulation result:'))],name
    print(name,'PASS',*lines,sep='\n')
