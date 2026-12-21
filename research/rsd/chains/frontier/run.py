import hashlib,gzip,csv,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
d=Path(__file__).resolve().parent
root=d.parents[1]
build,dest,*windows=[Path(s).resolve() for s in sys.argv[1:]]
assert len(windows) in [1,2]
dest.mkdir()
jobs=[]
refs=[('a',root/'cbp-time/windows.csv'),('b',root/'cbp-later/inputs.csv')] if len(windows)==2 else [('c',d.parent/'inputs/inputs.csv')]
for (k,manifest),loc in zip(refs,windows):
    for m in csv.DictReader(manifest.open()):
        path=loc/(m['group']+'.gz')
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==m['record_sha256']
        jobs.append((k+'_'+m['group'],path))
assert len(jobs)==6*len(windows)
def run(pair):
    name,path=pair
    p=dest/name
    p.mkdir()
    with (p/'sim.log').open('wb') as f:
        subprocess.run([build/'test','-E','400000',path],cwd=p,stdout=f,stderr=subprocess.STDOUT,check=True)
    print(name,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','4'))) as pool:list(pool.map(run,jobs))
