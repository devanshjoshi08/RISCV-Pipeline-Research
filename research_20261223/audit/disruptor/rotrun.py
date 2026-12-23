from pathlib import Path
import time,subprocess
d=Path('../../scratch/audit_disruptor')
t=time.monotonic()
for seed,m in [(17772,'Solo'),(62987,'Rotate'),(73441,'Rotate'),(31011,'Solo'),(83144,'Rotate')]:
    elapsed=time.monotonic()-t
    if elapsed>27:break
    reps=7 if m=='Rotate'else 16
    out=Path(m+str(seed)+'.csv')
    with out.open('x')as f:
        subprocess.run(['java','-Xms256m','-Xmx256m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=4','-cp',str(d/'rot')+':'+str(d/'stock'),m,str(seed),str(reps),'196608'],timeout=40-elapsed,check=True,stdout=f)
    assert len(out.read_text().splitlines())==1+(reps+2)*(48 if m=='Rotate'else 4)
    print(out,time.monotonic()-t,flush=True)
