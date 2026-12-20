from pathlib import Path
import csv,re,sys,subprocess,hashlib,lzma,json
from concurrent.futures import ThreadPoolExecutor
dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
names={}
for row in json.loads(Path(sys.argv[2]).read_text())['files']:
    matched=re.fullmatch(r'([0-9]+\.[\w]+)-(\d+)B\.champsimtrace\.xz',row['key'])
    assert matched,row['key']
    n=matched[1]
    names[n]=min(names.get(n,(10**9,'')),(int(matched[2]),row['key']))
assert len(names)==20
def fetch(item):
    name,(_,key)=item
    path=dest/(name+'.xz')
    url='https://zenodo.org/records/10960004/files/'+key
    for limit in (6,12,24):
        size=limit<<20
        if not path.exists() or path.stat().st_size<size:
            tmp=path.with_suffix('.part')
            r=subprocess.run(['curl','-fsSL','--max-time','100','--retry','2','--range',f'0-{size-1}','--max-filesize',str(size),url,'-o',tmp])
            if r.returncode or tmp.stat().st_size!=size:
                print('Fetch failed',name,limit,flush=True)
                return name,key,0,'unavailable'
            tmp.replace(path)
        data=path.read_bytes()
        got=lzma.LZMADecompressor().decompress(data,max_length=192000000)
        if len(got)==192000000:
            print('Acquired',name,len(data),flush=True)
            return name,key,len(data),hashlib.sha256(data).hexdigest()
    return name,key,0,'too_short'
with ThreadPoolExecutor(2) as pool:
    rows=list(pool.map(fetch,sorted(names.items())))
with (dest/'sources.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['program','file','bytes','sha256']);w.writerows(rows)
assert all(r[2] for r in rows)
