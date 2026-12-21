from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,sys,subprocess,csv
here=Path(__file__).resolve().parent
binary,batch,out=map(Path,sys.argv[1:4])
out.mkdir()
r=next(r for r in csv.DictReader((here.parent/'newapps/manifest.csv').open()) if r['program']=='cobs')
for ext in ('trace','hex'):
    assert hashlib.sha256((batch/('cobs.'+ext)).read_bytes()).hexdigest()==r[ext+'_sha256']
def run(job):
    view,mask=job
    with (out/f'{view}_{mask}.log').open('xb') as f:
        subprocess.run([binary,batch/'cobs.trace','+ROM='+str(batch/'cobs.hex'),'+subset='+str(mask),'+tc_'+view],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
with ThreadPoolExecutor(4) as pool:
    list(pool.map(run,[(v,i) for v in ['short','local'] for i in range(8)]))
