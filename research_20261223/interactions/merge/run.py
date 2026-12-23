#!/usr/bin/env python3
from pathlib import Path
import sys,hashlib,csv,time,subprocess
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'aliases'))
from run import cases
def selected(s):
    if s=='extra':
        for r in csv.DictReader((here/'extra.csv').open()):
            p=here/'.tmp'/r['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];yield p,r['name']
    else: yield from cases(s)
if __name__=='__main__':
    tool,out,suites,*args=sys.argv[1:];tmp=here/(out+'.tmp');h=None;now=time.monotonic()
    with tmp.open('w') as f:
        for s in suites.split(','):
            k=0
            for p,n in selected(s):
                r=subprocess.run([here/tool,p,n,s,*args],capture_output=True,text=True)
                if r.returncode:raise ValueError((p,r.returncode,r.stderr))
                header,rows=r.stdout.split('\n',1)
                if not h:h=header;print(h,file=f)
                assert header==h and rows.strip()
                f.write(rows);f.flush();k+=1
            print(round(time.monotonic()-now,2),s,k,flush=True)
    tmp.replace(here/out)
