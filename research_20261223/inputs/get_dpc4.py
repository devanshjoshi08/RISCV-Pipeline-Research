"""First lexicographic GTrace of each DPC4 workload family, for independent frontend testing."""
from get_server import ROOT,get
from pathlib import Path
import argparse,csv,hashlib,sys,subprocess
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--set',choices=['gtrace_v2','ai-ml','Graph'],default='gtrace_v2')
    arg.add_argument('--mib',type=int,default=16)
    arg.add_argument('--index',type=int,default=0)
    arg.add_argument('--out',type=Path)
    a=arg.parse_args()
    root=a.out or ROOT/'scratch/traces'/a.set
    base='https://traces.rbera.com/dpc4/'
    manifest=ROOT/'scratch/external/dpc4.txt'
    if not manifest.exists():
        manifest.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['curl','-fsSL','--max-time','30',base+'manifest.txt','-o',manifest],check=True)
    groups={}
    for r in csv.DictReader((s for s in manifest.read_text().splitlines() if not s.startswith('#')),delimiter='\t'):
        path=r['path']
        if not path.startswith(a.set+'/'):continue
        k=path.split('/')[1] if a.set=='gtrace_v2' else Path(path).name.split('.champsim')[0].rsplit('.',1)[0]
        if a.set=='Graph':k=path.split('/')[1]+'-'+Path(path).name.split('-')[0]
        groups.setdefault(k,[]).append((path,int(r['size_bytes'])))
    w=csv.writer(sys.stdout,lineterminator='\n');fail=[]
    w.writerow(['name','path','url','start','end','total','sha256'])
    for name,items in sorted(groups.items()):
        if len(items)<=a.index:continue
        key,total=sorted(items)[a.index];end=a.mib<<20
        if not key.endswith(('.gz','.xz')):raise ValueError(key)
        p=root/f'{name}.{a.index}.0-{a.mib}{Path(key).suffix}prefix'
        print(key,end,file=sys.stderr,flush=True)
        try:get(base+key,0,end,total,p)
        except RuntimeError as exc:fail.append(str(exc)); print(str(exc),file=sys.stderr); continue
        w.writerow([name,p.name,base+key,0,end,total,hashlib.sha256(p.read_bytes()).hexdigest()]);sys.stdout.flush()
    if fail: raise SystemExit(fail)
if __name__=='__main__':main()
