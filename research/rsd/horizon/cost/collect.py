"""Log actual wrong-path cost for each stock mistake in the paired diagnosis build."""
from pathlib import Path
import sys,csv,gzip,hashlib,os,subprocess
from concurrent.futures import ThreadPoolExecutor
d=Path(__file__).resolve().parent
src,work,early,late=map(lambda x:Path(x).resolve(),sys.argv[1:])
work.mkdir()
def run(r):
    k,g=r['window'],r['category']
    manifest='cbp-time/windows.csv' if k=='a' else 'cbp-later/inputs.csv'
    info=next(m for m in csv.DictReader((d.parents[1]/manifest).open()) if m['group']==g)
    path=(early if k=='a' else late)/(g+'.gz')
    assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==info['record_sha256']
    loc=work/(k+'_'+g)
    loc.mkdir()
    with (loc/'sim.log').open('wb') as f:
        subprocess.run([src/'test','-E','400000',path],cwd=loc,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,POLICY='0',SKIP=r['warm']),check=True)
    print(loc.name,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','3'))) as pool:
    list(pool.map(run,csv.DictReader((d.parent/'teacher/inputs.csv').open())))
