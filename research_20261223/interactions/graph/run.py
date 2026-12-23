#!/usr/bin/env python3
import csv,sys,hashlib,pathlib,subprocess,time
base=pathlib.Path(__file__).resolve().parent
if __name__=='__main__':
    tool,output,*args=sys.argv[1:];dest=base/output;tmp=dest.with_suffix('.csv.tmp')
    header=None;start=time.monotonic()
    with tmp.open('w') as f:
        for row in csv.DictReader(open(base/'manifest.csv')):
            p=base.parents[1]/'scratch/traces/Graph'/row['path']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
            v=subprocess.run([base/tool,p,row['name'],*args],stdout=subprocess.PIPE,text=True,check=True)
            h,body=v.stdout.split('\n',1)
            if header is None:header=h;print(h,file=f)
            assert h==header and body.strip()
            f.write(body);f.flush();print(round(time.monotonic()-start,1),row['name'],flush=True)
    tmp.replace(dest)
