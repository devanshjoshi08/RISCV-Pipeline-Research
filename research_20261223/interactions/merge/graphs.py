"""Download public anonymous edge lists only. Keep compressed inputs local."""
from pathlib import Path
import csv,hashlib,subprocess
here=Path(__file__).resolve().parent
temp=here/'.tmp';temp.mkdir(exist_ok=True)
with (here/'graphs.csv.tmp').open('w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['graph','url','bytes','sha256'])
    for graph in ('cit-HepPh','web-Stanford','soc-pokec-relationships'):
        url='https://snap.stanford.edu/data/'+graph+'.txt.gz'
        out=temp/(graph+'.txt.gz');part=out.with_suffix('.part')
        if not out.exists():
            subprocess.run(['curl','-fsSL','--retry','2','--max-filesize','160000000','--max-time','110',url,'-o',part],check=True)
            subprocess.run(['gzip','-t',part],check=True)
            part.replace(out)
        print(graph,out.stat().st_size,flush=True)
        w.writerow([graph,url,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest()]);f.flush()
(here/'graphs.csv.tmp').replace(here/'graphs.csv')
