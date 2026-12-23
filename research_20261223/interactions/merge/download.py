"""Additional GraphMineSuite slices, never redistribute private copies of traces."""
from pathlib import Path
import csv,sys,hashlib
base=Path(__file__).resolve().parent
root=base.parents[1]
sys.path.insert(0,str(root/'inputs'))
from get_server import get
source=root/'scratch/external/dpc4.txt'
already={r['url'] for r in csv.DictReader((root/'inputs/Graph_prefix.csv').open())}
target=base/'.tmp'
out=base/'extra.csv'
with (base/'extra.csv.tmp').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['name','path','url','start','end','total','sha256'])
    for r in csv.DictReader((s for s in source.read_text().splitlines() if not s.startswith('#')),delimiter='\t'):
        path=r['path']
        if not path.startswith('Graph/GMS/gms.'):continue
        if not any(q in path for q in ['triangle_count','maximal_clique','k_clique_count_set','k_clique_star']):continue
        url='https://traces.rbera.com/dpc4/'+path
        if url in already:continue
        name=Path(path).name.split('.champsimtrace')[0]; total=int(r['size_bytes']);end=8<<20
        p=target/(name+'.gzprefix')
        print(name,flush=True)
        get(url,0,end,total,p)
        w.writerow([name,p.name,url,0,end,total,hashlib.sha256(p.read_bytes()).hexdigest()]);f.flush()
(base/'extra.csv.tmp').replace(out)
