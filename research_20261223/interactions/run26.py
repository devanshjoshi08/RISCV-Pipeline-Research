#!/usr/bin/env python3
import argparse,csv,hashlib,os,pathlib,subprocess,time
P=pathlib.Path
here=P(__file__).resolve().parent
def records(source):
    root=P(os.environ.get('CHAMP26_ROOT',here.parent/'scratch/traces/spec26'))
    with (here.parent/'inputs'/source).open() as f:
        for r in csv.DictReader(f):
            p=root/r['path']
            if r['start']!='0' or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']: raise ValueError(f'Bad prefix {p}')
            yield p,r['name']
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('tool')
    ap.add_argument('output')
    ap.add_argument('args',nargs='*')
    ap.add_argument('--source',default='spec26_prefix.csv')
    a=ap.parse_args()
    dest=here/a.output;tmp=dest.with_suffix(dest.suffix+'.tmp')
    header=None;start=time.monotonic()
    with tmp.open('w') as f:
        for p,name in records(a.source):
            r=subprocess.run([here/a.tool,p,name,*a.args],check=True,stdout=subprocess.PIPE,text=True)
            h,body=r.stdout.split('\n',1)
            if not header:
                header=h;print(h,file=f)
            if h!=header or not body.strip():raise ValueError(r.stdout[:200])
            f.write(body);f.flush();print(round(time.monotonic()-start,1),name,flush=True)
    tmp.replace(dest)
if __name__=='__main__':main()
