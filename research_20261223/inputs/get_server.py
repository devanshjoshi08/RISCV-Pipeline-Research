"""Bounded byte prefixes of Schall et al.'s server trace collection. Save ranges and checksums, never redistribute traces."""
from pathlib import Path
import argparse, json, re, subprocess, hashlib, csv, io, sys
ROOT=Path(__file__).resolve().parents[1]
BASE='https://zenodo.org/records/13133243/files/'
API='https://zenodo.org/api/records/13133243'
def get(url,a,b,total,p):
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        if p.stat().st_size!=b-a: raise RuntimeError(p)
        return
    part=p.with_suffix('.part')
    try:
        r=subprocess.run(['curl','-fsSL','--retry','2','--max-time','140','--max-filesize',str(b-a),'--range',f'{a}-{b-1}','-D','-','-o',str(part),url],capture_output=True,text=True)
        if r.returncode or not re.search(rf'(?im)^content-range:\s*bytes {a}-{b-1}/{total}\s*$',r.stdout) or part.stat().st_size!=b-a:
            raise RuntimeError(f'{url} {a} {b} failed: {r.stderr}')
        part.rename(p)
    finally:
        part.unlink(missing_ok=True)
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--out',type=Path,default=ROOT/'scratch/traces/server')
    arg.add_argument('--mib',type=int,default=16)
    arg.add_argument('--match',default='.')
    arg.add_argument('--skip',type=int,default=0, help='Skip this many MiB per file (for contiguous extensions)')
    arg.add_argument('--check',type=Path,help='Validate ranges in this CSV in --out (offline)')
    a=arg.parse_args()
    if a.check:
        for row in csv.DictReader(a.check.open()):
            p=a.out/row['path']
            if p.stat().st_size!=int(row['end'])-int(row['start']) or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']: raise RuntimeError(p)
        return
    meta=ROOT/'scratch/external/13133243.json'
    if not meta.exists():
        meta.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['curl','-fsSL','--max-time','25',API,'-o',str(meta)],check=True)
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['name','path','url','start','end','total','sha256'])
    fail=[]
    for r in sorted(json.loads(meta.read_text())['files'],key=lambda f:f['key']):
        key=r['key']; name=key.split('.')[0]
        if 'nodeapp-small' in name or not re.search(a.match,name): continue
        start=a.skip<<20; end=start+(a.mib<<20)
        if not (0<=start<end<=r['size']):raise ValueError((start,end))
        p=a.out/f'{name}.{a.skip}-{a.skip+a.mib}.gzprefix'
        print(name,start,end,file=sys.stderr,flush=True)
        try: get(BASE+key,start,end,r['size'],p)
        except RuntimeError as exc:
            fail.append(str(exc)); print(str(exc),file=sys.stderr); continue
        w.writerow([name,p.name,BASE+key,start,end,r['size'],hashlib.sha256(p.read_bytes()).hexdigest()]); sys.stdout.flush()
    if fail:raise SystemExit(fail)
if __name__=='__main__':main()
