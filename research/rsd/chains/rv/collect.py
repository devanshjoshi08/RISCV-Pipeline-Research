"""Join existing timing binaries to the 68 verified architectural traces."""
from pathlib import Path
import hashlib,lzma,sys,os,tarfile,csv,json,resource,subprocess,tempfile,re
assert __debug__
d=Path(__file__).resolve().parent
root=d.parents[1]
sys.path.insert(0,str(root/'tc/cross'))
from run import manifest
def compact(blob,expected):
    lines=blob.decode().splitlines()
    prefix=''.join(','.join(t.split(',')[:22])+'\n' for t in lines)
    assert hashlib.sha256(prefix.encode()).hexdigest()==expected
    rows=[]
    for line in lines:
        (n,pc,rn,ex,ret,wb,ld,d32,both,floor,nodes,leaves,depth,last,lload,hidden,learned,rep,fresh,done,start,ahead,
         lateN,lateL,lrn,base,ag,moved,early,instant)=map(int,line.split(','))
        # Miss ordinal, PC and retirement tick come from the already checked retirement log.
        # For completed operands, only the by-rename predicate is needed.
        values=[ex-rn,ret-ex,max(0,wb-rn),ld,d32,both,floor-rn,nodes,leaves,depth,max(0,last-rn),max(0,lload-rn),hidden,learned,rep,fresh,
                done-rn,rn-start,ahead-rn,lateN,lateL,rn-lrn if lrn else 0,max(0,base-lrn) if lrn else 0,ag-lrn,moved-rn,early-rn,instant-rn]
        rows.append(','.join(map(str,values)))
    return '\n'.join(rows)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def collect(paths):
    work,*folders=paths
    prior={p:h for h,p in (s.split() for s in (d/"first.sha256").read_text().splitlines())}
    assert len(folders)==4
    with tarfile.open(root/'horizon/load/captures.tar.xz') as tar:
        logs={f.name[:-4]:tar.extractfile(f).read() for f in tar}
    out={}
    with tempfile.TemporaryDirectory(dir='/tmp') as temp:
        tmp=Path(temp)
        exe=tmp/'study'
        subprocess.run(['c++','-O3','-Wall','-Wextra','-Werror','-std=c++17',d/'study.cc','-o',exe],cwd=tmp,env=dict(os.environ,TMPDIR=temp),check=True)
        for group,path in zip(('old45','new9','eight','long'),folders):
            for m in manifest(group):
                p=m['program'];assert p not in out
                log=logs.pop(p)
                assert (work/(p+'.log')).read_bytes()==re.sub(rb'^MISS .*\n',b'',log,flags=re.M)
                data=re.findall(rb'^MISS (.*)$',log,re.M)
                miss=tmp/'miss';miss.write_bytes(b'\n'.join(data)+b'\n')
                trace=path/(p+'.trace')
                assert sha(trace)==m['trace_sha256']
                raw=work/(p+'.bin')
                with trace.open('rb') as f:r=subprocess.run([exe,raw,miss],stdin=f,capture_output=True,cwd=tmp)
                assert r.returncode==0,(p,r.stderr)
                assert len(r.stdout.splitlines())==len(data)
                out[p]=[sha(raw),list(map(int,r.stderr.split())),compact(r.stdout,prior[p])]
            print(group,len(out),flush=True)
    assert len(out)==68 and not logs
    return out
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    write=sys.argv[1:2]==['--write']
    result=collect([Path(p).resolve() for p in sys.argv[1+int(write):]])
    dst=d/'evidence.json.xz'
    if write:dst.write_bytes(lzma.compress(json.dumps(result,sort_keys=True).encode(),preset=3))
    else:assert result==json.loads(lzma.decompress(dst.read_bytes()))
