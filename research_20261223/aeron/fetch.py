"""Get only Aeron C client source at the exact revision into ignored scratch."""
from pathlib import Path,PurePosixPath
import hashlib,subprocess,tarfile
rev='fd22d374f0c0736c4fabe4920b21f515c4e4d077'
p=Path(__file__).resolve().parents[1]/'scratch'/'aeron'
p.mkdir(exist_ok=True,parents=True)
arc=p/'client.tar.gz'
if not arc.exists():
    tmp=p/'client.partial'
    subprocess.run(['curl','-fLsS','--max-filesize','64000000','--retry','2','--max-time','70','-o',str(tmp),'https://codeload.github.com/aeron-io/aeron/tar.gz/'+rev],check=True)
    tmp.rename(arc)
prefix='aeron-'+rev+'/aeron-client/src/main/c/'
total=0
with tarfile.open(arc,'r:gz')as f:
    for m in f:
        if not m.name.startswith(prefix)or not m.isfile():continue
        key=PurePosixPath(m.name[len(prefix):])
        assert not key.is_absolute() and '..'not in key.parts and m.size<8000000
        if key.suffix not in ('.h','.c','.in'):continue
        total+=m.size;assert total<50000000
        dest=p/'c'/key
        dest.parent.mkdir(exist_ok=True,parents=True)
        x=f.extractfile(m).read()
        dest.write_bytes(x)
        print(hashlib.sha256(x).hexdigest(),dest.relative_to(p.parents[1]),sep='  ')
assert (p/'c/aeron_publication.c').is_file()
