"""Fetch the highest-weight SimPoint prefix per SPEC26 program in ChampSim2 v2 format."""
from get_server import ROOT,get
from pathlib import Path
import argparse, csv, subprocess, sys, hashlib, json
base='https://traces.rbera.com/champsim2/spec26/'
external=ROOT/'scratch/external'
def static(key,p,sha=None):
    if not p.exists():
        p.parent.mkdir(exist_ok=True,parents=True)
        subprocess.run(['curl','-fsSL','--max-time','30','--retry','2',base+key,'-o',str(p)],check=True)
    blob=p.read_bytes()
    if sha and hashlib.sha256(blob).hexdigest()!=sha: raise ValueError(p)
    return blob.decode()
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--mib',type=int,default=16)
    arg.add_argument('--out',type=Path,default=ROOT/'scratch/traces/spec26')
    arg.add_argument('--rank',type=int,default=0)
    arg.add_argument('--skip',type=int,default=0)
    a=arg.parse_args()
    d={r['path']:r for r in csv.DictReader((s for s in static('manifest.txt',external/'spec26.txt').splitlines() if not s.startswith('#')),delimiter='\t')}
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['name','path','url','start','end','total','sha256','weight','kept_weight','interval','full_sha256'])
    fail=[]
    for k in sorted(d):
        if not k.endswith('.json'):continue
        sm=json.loads(static(k,external/k,d[k]['sha256']))
        sp=sorted(sm['simpoints'],key=lambda s:(-s['weight'],s['cluster']))
        if len(sp)<=a.rank:continue
        pt=sp[a.rank]
        name=sm['benchmark']+'.sp'+str(pt['cluster'])
        key=name+'.champsim2.zst'
        r=d[key]
        start=a.skip<<20;end=start+(a.mib<<20)
        if not (0<=start<end<=int(r['size_bytes'])):raise ValueError((start,end))
        p=a.out/f'{name}.{a.skip}-{a.skip+a.mib}.zstprefix'
        print(name,start,end,file=sys.stderr,flush=True)
        try: get(base+key,start,end,int(r['size_bytes']),p)
        except RuntimeError as exc:
            fail.append(str(exc)); print(str(exc),file=sys.stderr);continue
        w.writerow([name,p.name,base+key,start,end,r['size_bytes'],hashlib.sha256(p.read_bytes()).hexdigest(),pt['weight'],sm['kept_weight'],pt['interval'],r['sha256']]);sys.stdout.flush()
    if fail:raise SystemExit(fail)
if __name__=='__main__':main()
