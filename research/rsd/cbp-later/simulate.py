"""Run paired CBP cases, retaining every attempted case status and raw log."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'cbp-time'))
from run import GROUPS,run
POLICIES=(0,1,3,4)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('--groups',nargs='+',choices=GROUPS,default=GROUPS)
    parser.add_argument('--workers',type=int,choices=[1,2],default=2)
    args=parser.parse_args()
    work=args.work.resolve()
    with (work/'attempts.csv').open() as stream:
        eligible={r['group'] for r in csv.DictReader(stream) if r['status']=='verified'}
    if not set(args.groups)<=eligible:
        raise ValueError('all selected inputs must have been verified')
    failures=[]
    with (work/'runs.csv').open('a',newline='') as f, ThreadPoolExecutor(max_workers=args.workers) as pool:
        writer=csv.writer(f,lineterminator='\n')
        if not f.tell():
            writer.writerow(['group','policy','status','details'])
        jobs={pool.submit(run,work,g,m):(g,m) for g in args.groups for m in POLICIES}
        for job in as_completed(jobs):
            g,m=jobs[job]
            try:
                job.result()
                writer.writerow((g,m,'pass',''))
            except Exception as e:
                writer.writerow((g,m,'failed',str(e)))
                failures.append((g,m))
            f.flush()
    if failures:
        raise ValueError(failures)


if __name__=='__main__':
    main()
