import pathlib,time,subprocess,sys
d=pathlib.Path('../../scratch/audit_disruptor')
t0=time.monotonic()
for seed,stock,r in [(62741,False,8),(95182,False,8),(43811,True,8),(85603,False,8)]:
    elapsed=time.monotonic()-t0
    if elapsed>39:break
    c='stock' if stock else 'classes'
    out=pathlib.Path(f'{c}{seed}.csv')
    if out.exists(): raise ValueError(out)
    with out.open('w')as f:
        subprocess.run(['java','-Xms256m','-Xmx256m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=4','-cp',str(d/c), 'Stock' if stock else 'Trial',str(seed),str(r),'262144'],stdout=f,check=True,timeout=56-elapsed)
    assert len(out.read_text().splitlines())==1+(r+2)*(16 if stock else 48)
    print(out,time.monotonic()-t0,flush=True)
