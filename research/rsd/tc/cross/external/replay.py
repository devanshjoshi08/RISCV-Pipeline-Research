"""Run the relinked, passively observed six-program suite on unchanged traces."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import resource
import subprocess as sp
import time

from verify import GROUPS, digest, verify, ENTRY, MANIFEST

def split_log(data):
    first=data.index(b'\nRPH ')+1
    return data[:first],data[first:]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('copies',type=Path,help='Output directory from relink.py')
    p.add_argument('batch',type=Path,help='Generated input batch')
    p.add_argument('--original',type=Path,help='Original logs, if archives are not yet available')
    p.add_argument('--workers',type=int,choices=[1,2,3],default=3)
    p.add_argument('--resume',action='store_true')
    a=p.parse_args()
    rows=verify(a.original)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    logs=a.copies/'logs'
    logs.mkdir(exist_ok=a.resume)
    commands={}
    for prog in ENTRY:
        trace=(a.batch/(prog+'.trace')).resolve()
        rom=(a.batch/(prog+'.hex')).resolve()
        assert digest(trace.read_bytes())==MANIFEST[prog]['trace_sha256']
        assert digest(rom.read_bytes())==MANIFEST[prog]['hex_sha256']
        for group,modes in GROUPS.items():
            arm='matched' if group=='long' else group
            exe=(a.copies/arm/'obj_dir/VTop').resolve()
            assert exe.is_file()
            for mode,extra in modes.items():
                commands[prog,mode]=[exe,trace,'+ROM='+str(rom),*extra]
    assert len(commands)==60
    def run(job):
        prog,mode=job
        path=logs/(prog+'_'+mode+'.log')
        start=time.monotonic()
        if not (path.exists() and a.resume):
            env=dict(os.environ,TC_ENTRY_LIST=str((a.copies/(prog+'.entries')).resolve()))
            temp=path.with_suffix('.tmp')
            with temp.open('xb') as log:
                sp.run(commands[job],env=env,stdout=log,stderr=sp.STDOUT,timeout=900,check=True)
            assert not path.exists()
            temp.rename(path)
        data,regions=split_log(path.read_bytes())
        assert digest(data)==rows[job][0]['log_sha256'] and regions.count(b'RPH ')==4,job
        print(prog,mode,'matched',round(time.monotonic()-start,2),flush=True)
    jobs=sorted(commands,key=lambda job:-rows[job][0]['cycles'])
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(run,jobs))
    print('Complete replay of',len(jobs),'logs')
if __name__=='__main__':
    main()
