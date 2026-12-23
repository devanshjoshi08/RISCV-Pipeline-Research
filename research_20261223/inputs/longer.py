"""Extend selected verified offsets, preserving original prefixes. Writes a reassembled prefix."""
from get_server import ROOT,get
from pathlib import Path
import csv,sys,hashlib,argparse,re
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('dataset',choices=['spec26','server','gtrace_v2','spec26_phase2'])
    arg.add_argument('match')
    arg.add_argument('end_mib',type=int)
    a=arg.parse_args()
    prefix=a.dataset+('_prefix' if a.dataset!='spec26_phase2' else '')
    src=ROOT/'scratch/traces'/a.dataset
    out=src.with_name(a.dataset+'_long')
    out.mkdir(parents=True,exist_ok=True)
    w=csv.writer(sys.stdout,lineterminator='\n'); w.writerow(['name','path','url','start','end','total','sha256'])
    for r in csv.DictReader((ROOT/'inputs'/(prefix+'.csv')).open()):
        if not re.search(a.match,r['name']):continue
        n=int(r['end']); assert int(r['start'])==0 and n==(16<<20)
        b=src/r['path']
        if hashlib.sha256(b.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(b)
        limit=a.end_mib<<20
        if not n<limit<int(r['total']):raise ValueError(limit)
        p=out/(r['path'].replace('.0-16.',f'.0-{a.end_mib}.'))
        tmp=p.with_suffix('.tmp')
        if not p.exists():
            with tmp.open('wb') as f:
                f.write(b.read_bytes())
                while n<limit:
                    end=min(n+(16<<20),limit)
                    ss=out/'parts'/(r['name']+f'.{n}.{end}')
                    print(r['name'],n,end,file=sys.stderr,flush=True)
                    get(r['url'],n,end,int(r['total']),ss)
                    f.write(ss.read_bytes())
                    n=end
            tmp.replace(p)
        if p.stat().st_size!=limit:raise ValueError(p)
        w.writerow([r['name'],p.name,r['url'],0,limit,r['total'],hashlib.sha256(p.read_bytes()).hexdigest()]);sys.stdout.flush()
if __name__=='__main__':main()
