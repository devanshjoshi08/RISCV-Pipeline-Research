"""Run frozen CBP timing cases in isolated subdirectories with at most two workers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import time

GROUPS=('int','fp','media','compress','infra','web')
POLICIES=(0,1,3)


def run(work,group,mode):
    exe=work/'cbp/cbp'
    trace=work/'windows'/(group+'.gz')
    out=work/'runs'/f'{group}_{mode}'
    out.mkdir(parents=True)
    command=[exe,'-E','400000',trace]
    (out/'command.txt').write_text(f'E23_POLICY={mode} '+' '.join(map(str,command))+'\n')
    start=time.monotonic()
    with (out/'sim.log').open('wb') as stream:
        subprocess.run(command,cwd=out,env={**os.environ,'E23_POLICY':str(mode)},
                       stdout=stream,stderr=subprocess.STDOUT,check=True)
    print(group,mode,round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('--workers',type=int,choices=[1,2],default=2)
    args=parser.parse_args()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs=[pool.submit(run,args.work.resolve(),group,mode) for group in GROUPS for mode in POLICIES]
        for job in jobs:
            job.result()
