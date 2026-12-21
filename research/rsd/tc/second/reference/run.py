"""Run all frozen TAGE-37 sensitivity jobs. No scoring or pruning."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import resource
import subprocess as sp
import time

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent
RSD=HERE.parents[2]
MODES=('stock','raw','literal','quantized')
GROUPS=('int','fp','media','compress','infra','web')
STAGES=('a','b')


def read(file):
    with (RSD/file).open() as f:
        return {r['group']:r for r in csv.DictReader(f)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('build','out','early','later'):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    a.out.mkdir()
    jobs=[]
    for stage,loc,key in zip(STAGES,[a.early,a.later],['cbp-time/windows.csv','cbp-later/inputs.csv']):
        refs=read(key)
        assert set(refs)==set(GROUPS)
        for group in GROUPS:
            path=(loc/(group+'.gz')).resolve()
            r=refs[group]
            raw=gzip.decompress(path.read_bytes())
            assert len(raw)==int(r['record_bytes'])
            assert hashlib.sha256(raw).hexdigest()==r['record_sha256']
            del raw
            for mode in MODES:
                jobs.append((stage,group,mode,path))
    def run(item):
        stage,g,mode,path=item
        d=a.out/f'{stage}_{g}_{mode}'
        d.mkdir()
        start=time.monotonic()
        with (d/'sim.log').open('wb') as log:
            sp.run([(a.build/mode).resolve(),'-E','400000',path],stdout=log,stderr=sp.STDOUT,
                   cwd=d,check=True)
        print(d.name,round(time.monotonic()-start,2),flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run,jobs))


if __name__=='__main__':
    main()
