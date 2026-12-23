"""Acquire CBP25 XZ file prefixes from public, fixed-version Zenodo objects. No tar extraction to disk."""
from get_server import ROOT,get
from pathlib import Path
import argparse,csv,hashlib,sys,shutil
SIZES=dict(int=28237176352,fp=9410597496,media=1284842208,compress=13380362876,infra=9433352116,web=16301813332)
END=dict(fp=110,int=227,compress=447,web=258,media=231,infra=274)
BASE='https://zenodo.org/records/15883615/files/'
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--out',type=Path,default=ROOT/'scratch/traces/cbpstream')
    arg.add_argument('--source-cache',type=Path,help='reuse validated SHA256 ranges in an existing directory')
    arg.add_argument('--manifest',type=Path,default=ROOT/'inputs/cbp_base_ranges.csv')
    arg.add_argument('--extend',nargs='*',help='groups or group:endMB (decimal) to extend')
    a=arg.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['group','start','end','sha256'])
    pos={k:0 for k in SIZES}
    def new(k,s,e,check=None):
        name=f'{k}.{s}.{e}'
        p=a.out/name
        if pos[k]!=s:raise RuntimeError('gap '+name)
        if not p.exists() and a.source_cache and (a.source_cache/name).exists():
            f=a.source_cache/name
            if hashlib.sha256(f.read_bytes()).hexdigest()!=check:raise RuntimeError(f)
            shutil.copyfile(f,p)
        get(BASE+k+'.tar.xz',s,e,SIZES[k],p)
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        if check and h!=check: raise RuntimeError(p)
        w.writerow([k,s,e,h]);sys.stdout.flush();pos[k]=e
    for r in csv.DictReader(a.manifest.open()):
        new(r['group'],int(r['start']),int(r['end']),r['sha256'])
    fail=[]
    for opt in a.extend or []:
        k,_,amount=opt.partition(':')
        target=int(amount or END[k])*1000000
        while pos[k]<target:
            e=min(pos[k]+24000000,target)
            print(k,pos[k],e,file=sys.stderr,flush=True)
            try:new(k,pos[k],e)
            except RuntimeError as exc:
                fail.append(str(exc));print(str(exc),file=sys.stderr,flush=True);break
    if fail: raise SystemExit(fail)
if __name__=='__main__':main()
