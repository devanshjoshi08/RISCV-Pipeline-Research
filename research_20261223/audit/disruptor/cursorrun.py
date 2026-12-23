from pathlib import Path
import subprocess,time
d=Path('../../scratch/audit_disruptor')
t=time.monotonic()
for seed in [80247,32189,53179]:
    elapsed=time.monotonic()-t
    if elapsed>26:break
    out=Path('Cursor'+str(seed)+'.csv')
    with out.open('x')as f:
        subprocess.run(['java','-Xms256m','-Xmx256m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=4','-cp',str(d/'stock'),'Cursor',str(seed),'7','196608'],timeout=44-elapsed,stdout=f,check=True)
    assert len(out.read_text().splitlines())==1+9*80
    print(out,time.monotonic()-t,flush=True)
