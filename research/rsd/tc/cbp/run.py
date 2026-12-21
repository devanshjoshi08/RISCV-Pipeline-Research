import os,sys,subprocess,time,hashlib,csv,gzip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
build,out,*data=[Path(a).resolve() for a in sys.argv[1:]]
assert len(data)==2 and __debug__;out.mkdir()
jobs=[]
for stage,loc,ref in zip(('a','b'),data,('cbp-time/windows.csv','cbp-later/inputs.csv')):
    with (repo/ref).open() as f:rows=list(csv.DictReader(f))
    for r in rows:
        g=r['group'];src=loc/(g+'.gz')
        assert hashlib.sha256(gzip.decompress(src.read_bytes())).hexdigest()==r['record_sha256']
        jobs.extend((stage,g,src,m) for m in (-1,0,1,2,3))
def run(args):
    stage,g,src,m=args
    d=out/(stage+'_'+g+'_'+str(m));d.mkdir()
    start=time.monotonic()
    with (d/'sim.log').open('wb') as log:
        cmd=[build/('stock' if m==-1 else 'measure'),'-E','400000',src]
        res=subprocess.run(cmd,cwd=d,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,HISTORY=str(m)))
    print(stage,g,m,res.returncode,round(time.monotonic()-start,2),flush=True)
    return res.returncode
with ThreadPoolExecutor(int(os.environ.get('TCJOBS','2'))) as pool:
    codes=list(pool.map(run,jobs))
assert len(codes)==60 and not any(codes)
