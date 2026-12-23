"""Reconstruct self-contained complete CBP25 windows from verified contiguous public XZ prefixes.
The first two windows of member 0 and first window of member 1 are the old A, B, C sets.
"""
from pathlib import Path
import csv,os,gzip,io,sys,subprocess,tarfile,zlib,lzma,hashlib,collections,argparse,re
ROOT=Path(__file__).resolve().parents[1]
def digest(b):return hashlib.sha256(b).hexdigest()
def archive(g,rows,source):
    decoder=lzma.LZMADecompressor()
    raw=io.BytesIO();pos=0
    for r in rows:
        start,end=int(r['start']),int(r['end'])
        if start!=pos:raise ValueError((pos,start))
        path=source/f'{g}.{start}.{end}'
        b=path.read_bytes()
        if digest(b)!=r['sha256'] or len(b)!=end-start:raise ValueError(path)
        raw.write(decoder.decompress(b))
        pos=end
    raw.seek(0)
    return raw,pos
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--source',type=Path,default=ROOT/'scratch/traces/cbpstream')
    arg.add_argument('--dest',type=Path,default=ROOT/'scratch/traces/cbp')
    arg.add_argument('--manifest',type=Path,default=ROOT/'inputs/cbp_ranges.csv')
    arg.add_argument('--chunks',type=int,default=3)
    arg.add_argument('--unit',type=int,default=2400000)
    arg.add_argument('--groups',nargs='*')
    a=arg.parse_args()
    a.dest.mkdir(parents=True,exist_ok=True)
    exe=ROOT/'scratch/bin/cbp_count'
    exe.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',ROOT/'inputs/cbp_count.cc','-o',exe],check=True)
    gr=collections.defaultdict(list)
    for r in csv.DictReader(a.manifest.open()):gr[r['group']].append(r)
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['group','member','window','path','xz_prefix','tar_data','gz_size','first_instruction','instructions','conditional','loads','stores','start_byte','end_byte','record_sha256','gzip_sha256'])
    for g in a.groups or sorted(gr):
        raw,end=archive(g,gr[g],a.source)
        with tarfile.open(fileobj=raw,mode='r:') as tar:
            while True:
                try:m=tar.next()
                except tarfile.ReadError as exc:
                    if 'unexpected end' in str(exc):break
                    raise
                if m is None:break
                if not m.isfile():continue
                match=re.fullmatch(rf'{g}/{g}_(\d+)_trace\.gz',m.name)
                if not match:raise ValueError(m.name)
                j=int(match[1])
                raw.seek(m.offset_data)
                decoder=zlib.decompressobj(31)
                payload=decoder.decompress(raw.read(min(m.size,64*1024*1024)),a.chunks*a.unit*30)
                lines=subprocess.run([exe,str(a.unit)],input=payload,capture_output=True,check=True).stdout.decode().splitlines()
                print(g,j,end,len(payload),len(lines),file=sys.stderr,flush=True)
                p=0
                for i,s in enumerate(lines[:a.chunks]):
                    count,q,nc,nl,ns=map(int,s.split())
                    data=payload[p:q]
                    path=a.dest/f'{g}_{j}_{i}.gz'
                    if not path.exists():
                        part=path.with_suffix('.part')
                        part.write_bytes(gzip.compress(data,compresslevel=1,mtime=0))
                        part.rename(path)
                    packed=path.read_bytes()
                    if gzip.decompress(packed)!=data or count!=a.unit*(i+1):raise ValueError(path)
                    w.writerow([g,j,i,path.name,end,m.offset_data,m.size,count-a.unit,a.unit,nc,nl,ns,p,q,digest(data),digest(packed)])
                    sys.stdout.flush();p=q
                del payload
        raw.close()
if __name__=='__main__':main()
