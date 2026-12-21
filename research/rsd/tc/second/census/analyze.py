"""Replay checked logs and tabulate exact and aliased static floors."""
from collections import Counter
from pathlib import Path
import csv, lzma, tarfile, sys, subprocess, tempfile
here=Path(__file__).resolve().parent
root=here.parent
modes=['raw','fixed','literal','spread','complete','pair']
names=('updates eligible contexts local_keys merged_keys involved conflicts exact_min '
       'local_min pooled_keys pooled_min mixed_keys shared_updates other_min combined_min').split()
assert __debug__
def collect(binary,group,manifest,controls):
    with tarfile.open(controls,'r:xz') as a:
        for row in csv.DictReader((root/manifest/'manifest.csv').open()):
            p=row['program']
            with lzma.open(here/'streams'/(p+'.xz')) as f: data=f.read()
            job=subprocess.run([binary],input=data,capture_output=True)
            assert job.returncode==0,(p,job.stderr[-300:])
            assert job.stderr==a.extractfile(p+'_literalL.log').read(),p
            lines=job.stdout.decode().splitlines()
            assert len(lines)==len(modes)
            for i,line in enumerate(lines):
                j,*vs=map(int,line.split(','))
                assert i==j and len(vs)==len(names) and vs[0]>0
                yield dict(program=p,group=group,mode=modes[i],**dict(zip(names,vs)))
def main():
    flags=['-Wall','-Wextra','-Werror','-std=c++17','-O3']
    with tempfile.TemporaryDirectory() as d:
        binary=Path(d)/'tally'
        subprocess.run(['c++',*flags,here/'tally.cc','-o',binary],check=True)
        by={}
        counts=Counter()
        with (here/'programs.csv').open('w' if '--create' in sys.argv else 'r') as f:
            out=None
            for group,manifest,control in [('old45','inputs','quant/old45_guard'),
                    ('new9','newapps','quant/new9_guard'),('confirmation','finalapps','blind/qloop')]:
                totals={m:Counter() for m in modes}
                for r in collect(binary,group,manifest,root/(control+'.tar.xz')):
                    if out is None:
                        if '--create' in sys.argv:
                            out=csv.DictWriter(f,list(r),lineterminator='\n')
                            out.writeheader()
                        else:out=csv.DictReader(f)
                    if '--create' in sys.argv:out.writerow(r)
                    else:assert next(out)=={k:str(v) for k,v in r.items()}
                    counts[r['program']]+=1
                    totals[r['mode']].update({k:r[k] for k in names})
                by[group]=totals
            if '--create' not in sys.argv:assert next(out,None) is None
        assert len(counts)==62 and set(counts.values())=={len(modes)}
        assert set(counts)=={p.stem for p in (here/'streams').glob('*.xz')}
        w=csv.DictWriter(sys.stdout,['group','mode']+names,lineterminator='\n')
        w.writeheader()
        for group,totals in by.items():
            for m,t in totals.items():w.writerow(dict(group=group,mode=m,**t))
if __name__=='__main__':main()
