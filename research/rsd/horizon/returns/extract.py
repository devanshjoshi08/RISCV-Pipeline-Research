"""Reconstruct compact call/return observations, with original input checks."""
from pathlib import Path
import csv, gzip, hashlib, lzma, subprocess, sys, tempfile

here=Path(__file__).resolve().parent
root=here.parents[1]
def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def jobs():
    first={r['group']:r for r in rows(root/'external/reader.csv')}
    for label,path in [('cbp1','cbp-time/windows.csv'),('cbp2','cbp-later/inputs.csv')]:
        for r in rows(root/path):
            name=r['group']
            if label=='cbp1':
                assert r['record_sha256']==first[name]['record_sha256']
                r['conditional']=first[name]['conditional']
            yield label,name,r['input_sha256'],r['record_sha256'],int(r['conditional'])
    for label in ('champ','e28','tc/regions'):
        meta={r['program']:r for r in rows(root/label/'manifest.csv')}
        for r in rows(root/label/'sources.csv'):
            name=r['program']
            yield label.replace('/','_'),name,r['sha256'],meta[name]['raw_sha256'],int(meta[name]['conditionals'])

def extract(dirs,dest):
    assert len(dirs)==5 and sys.byteorder=='little'
    paths=dict(zip(['cbp1','cbp2','champ','e28','tc_regions'],dirs))
    exe=dest/'read'
    subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-Werror',here/'read.cc','-o',exe],check=True)
    for label,name,compressed,raw,ncond in jobs():
        cbp=label.startswith('cbp')
        blob=(paths[label]/(name+('.gz' if cbp else '.xz'))).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==compressed,(label,name)
        data=gzip.decompress(blob) if cbp else lzma.LZMADecompressor().decompress(blob,max_length=192000000)
        assert hashlib.sha256(data).hexdigest()==raw,(label,name)
        p=subprocess.run([exe,'cbp' if cbp else 'x86'],input=data,capture_output=True)
        assert p.returncode==0,(label,name,p.stderr)
        count,flag=map(int,p.stderr.split())
        assert count==ncond,(name,count,ncond)
        (dest/(label+'_'+name)).write_bytes(flag.to_bytes(4,'little')+p.stdout)
        print(label,name,'parsed',flush=True)
        del data

if __name__=='__main__':
    extract(list(map(Path,sys.argv[2:])),Path(sys.argv[1]))
