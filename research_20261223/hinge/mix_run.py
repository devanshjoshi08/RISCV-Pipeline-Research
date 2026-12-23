from pathlib import Path
import subprocess,sys,time
p=Path(__file__).parent
for seed in (79411,37712,61239):
    ts=time.monotonic()
    out=p/f'mix{seed}.csv'
    result=subprocess.run(['scratch/hinge/mix',str(seed),'10'],check=True,capture_output=True,timeout=18)
    assert result.stdout.count(b'\n')==1+10*6*(10*7+2*(6+5))
    out.write_bytes(result.stdout)
    print(out,time.monotonic()-ts,flush=True)
