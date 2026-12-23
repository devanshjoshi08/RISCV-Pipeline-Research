"""Checkpoint cached 3M-instruction SPEC17 prefixes, re-fetch from Zenodo if needed."""
from pathlib import Path
import csv,hashlib,shutil,subprocess,sys,argparse
ROOT=Path(__file__).resolve().parents[1]
BASE='https://zenodo.org/records/10960004/files/'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',action='store_true')
    p.add_argument('--offline',action='store_true')
    a=p.parse_args()
    cache={'spec':Path('/tmp/rsd-e18/spec'),'late':Path('/tmp/rsd-e18/late'),'regions':Path('/tmp/rsd-tc.63vJe9Ee/regions/data')}
    base=ROOT/'scratch/traces/spec17'
    names=set()
    for r in csv.DictReader((ROOT/'inputs/spec17_prefix.csv').open()):
        if r['file'] in names:raise ValueError(r)
        names.add(r['file'])
        p=base/r['subset']/(r['program']+'.xz');p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            local=cache[r['subset']]/p.name
            if a.local and local.exists():shutil.copyfile(local,p)
            elif a.offline:raise FileNotFoundError(p)
            else:
                size=int(r['bytes'])
                tmp=p.with_suffix('.part')
                subprocess.run(['curl','-fsSL','--max-time','120','--retry','2','--max-filesize',str(size),'--range',f'0-{size-1}',BASE+r['file'],'-o',tmp],check=True)
                if hashlib.sha256(tmp.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(tmp)
                tmp.replace(p)
        if p.stat().st_size!=int(r['bytes']) or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(p)
    print(len(names),'verified contiguous prefixes')
if __name__=='__main__':main()
