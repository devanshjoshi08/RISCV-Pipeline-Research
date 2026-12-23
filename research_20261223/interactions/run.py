#!/usr/bin/env python3
"""Run one worker over verified SPEC trace prefixes without materializing uncompressed copies."""
import argparse, csv, hashlib, pathlib, os, subprocess, sys, time
P = pathlib.Path
here = P(__file__).resolve().parent
paths = dict(spec=P('/tmp/rsd-e18/spec'),late=P('/tmp/rsd-e18/late'),regions=P('/tmp/rsd-tc.63vJe9Ee/regions/data'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def records(source):
    root = P(os.environ.get("CHAMP_"+source.upper(),paths[source]))
    manifest=here/(source+'.csv')
    if not manifest.exists():
        manifest.write_bytes((root/'sources.csv').read_bytes())
    with manifest.open() as f:
        for r in csv.DictReader(f):
            p=root/(r['program']+'.xz')
            if p.stat().st_size!=int(r['bytes']) or sha(p)!=r['sha256']:
                raise ValueError(f'Bad prefix {p}')
            yield p,r['file'].split('.champsimtrace.')[0]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('tool')
    ap.add_argument('source',choices=paths)
    ap.add_argument('output')
    ap.add_argument('args',nargs='*')
    a=ap.parse_args()
    dest=here/a.output
    tmp=dest.with_suffix(dest.suffix+'.tmp')
    exe=here/a.tool
    header=None
    start=time.monotonic()
    with tmp.open('w') as f:
        for filename,label in records(a.source):
            r=subprocess.run([exe,filename,label,*a.args],stdout=subprocess.PIPE,text=True,check=True)
            h,body=r.stdout.split('\n',1)
            if not header:
                header=h; print(header,file=f)
            if header!=h or not body.strip(): raise ValueError(f'Unexpected output {r.stdout[:200]}')
            f.write(body); f.flush()
            print(f'{time.monotonic()-start:.1f}s {label}',file=sys.stderr,flush=True)
    tmp.replace(dest)
if __name__ == '__main__': main()
