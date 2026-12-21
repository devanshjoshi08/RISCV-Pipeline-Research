"""Store each complete provider log. Transpose fixed-width records before XZ."""
from pathlib import Path
import hashlib,lzma,re,csv,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from run import manifest
def encode(raw):
    parts=[]
    def one(m):
        parts.append(m[0])
        return b'P\n'
    other=re.sub(rb'^P .*\n',one,raw,flags=re.M)
    width=len(parts[0]) if parts else 0
    assert all(len(l)==width for l in parts)
    data=b''.join(parts)
    matrix=b''.join(data[i::width] for i in range(width))
    return lzma.compress(('%d %d '%(len(parts),width)).encode()+hashlib.sha256(raw).hexdigest().encode()+b'\n'+matrix+other,preset=2)
def decode(blob):
    meta,buf=lzma.decompress(blob).split(b'\n',1)
    n,w,d=meta.split()
    n,w=int(n),int(w)
    records=bytearray(n*w)
    for i in range(w):records[i::w]=buf[n*i:n*(i+1)]
    it=iter(range(n))
    def one(m):
        i=next(it)
        return records[i*w:(i+1)*w]
    raw=re.sub(rb'^P\n',one,buf[n*w:],flags=re.M)
    assert next(it,None) is None and hashlib.sha256(raw).hexdigest().encode()==d
    return raw
def pack(src,dst,earlier=None):
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['group','program','mode','first_sha256','corrected_sha256','delta_flags'])
    for g in ('old45','new9','eight'):
        assert '0 failures' in (src/(g+'.log')).read_text()
        for r in manifest(g):
            p=r['program']
            for m in ('exit','literalE'):
                name=p+'_'+m
                data=(src/g/(name+'.log')).read_bytes()
                assert data.count(b' done=1\n')==data.count(b'OBS cycles=')==1
                current=re.sub(rb'^D .*\n',b'',data,flags=re.M)
                # For fresh reproductions verify against the saved pilot digest.
                # The original capture supplied the raw pilot directory here.
                old=(earlier/g/(name+'.log')).read_bytes() if earlier else current
                count=0
                if old!=current:
                    a=old.splitlines()
                    b=current.splitlines()
                    assert len(a)==len(b)
                    for i,j in zip(a,b):
                        if i==j:continue
                        assert i[:2]==j[:2]==b'P ' and i[:-1]==j[:-1] and int(chr(i[-1]),16)^int(chr(j[-1]),16)==1
                        count+=1
                blob=encode(data)
                assert decode(blob)==data
                with (dst/(name+'.xz')).open('xb') as f:f.write(blob)
                out.writerow([g,p,m,hashlib.sha256(old).hexdigest(),hashlib.sha256(data).hexdigest(),count])
                sys.stdout.flush()
if __name__=='__main__':pack(*map(Path,sys.argv[1:]))
