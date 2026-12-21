"""Offline CBP25 member extraction and verification. Never invokes a predictor."""
import argparse, csv, gzip, hashlib, io, lzma, os, struct, subprocess, sys, tarfile, tempfile, zlib
from pathlib import Path
from fetch import SIZES, CACHE, EXTEND, sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'external'))
from reader import GROUPS, FIELDS, LIMIT, WARM, PIN, digest, check

LIB = {
    'trace_reader.h':'a66ebc1f892c67e26b460295e13eafc6bfa7105b99860e3c16c96eb92cfa3b32',
    'gzstream.h':'9cbc2a3d6876bd616e4af9b4a1c363a482432a408af53cc19e42c066a9d10690',
    'gzstream.cc':'cdcb06fd27aeabb71accc3816349add6df4110e98f05daf82aa80abeb7cd6f8c',
    'sim_common_structs.h':'76bbc93faa2488cb322d8e5382fc5e5d8e9d0e8773b791604c7b7d31721e33ad',
}


def rows(path):
    with path.open() as src:
        return list(csv.DictReader(src))


def compile_reader(cbp,prog,src=ROOT/"external/reader.cpp"):
    lib=cbp/'lib'
    for name,stamp in LIB.items():
        check(sha(lib/name)==stamp,(name,PIN))
    subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-O2','-DGZSTREAM_NAMESPACE=gz',
                    '-I'+str(lib),src,lib/'gzstream.cc','-lz','-o',prog],check=True)


def decode(prog,src,target,count):
    p=subprocess.run([prog,src,target,str(count)],capture_output=True,text=True)
    check(p.returncode==0,(src,p.stderr.strip()))
    stats,=[s.split()[1:] for s in p.stdout.splitlines() if s.startswith('STATS ')]
    return dict(zip(FIELDS,map(int,stats),strict=True))


def tar_first(buf):
    with tarfile.open(fileobj=io.BytesIO(buf),mode='r:') as archive:
        return next(m for m in archive if m.isfile())


def segments(w,g):
    out=[]
    for p in (w/'ranges').glob(g+'.*'):
        parts=p.name.split('.')
        if len(parts)==3 and parts[2].isdigit():
            out.append((int(parts[1]),int(parts[2]),p))
    return sorted(out)


def second(w,g,prior,source):
    """Discard the first member as XZ output flows past. Keep only the following bytes."""
    stream=lzma.LZMADecompressor()
    full=hashlib.sha256()
    pos=offset=0
    buf=bytearray()
    for start,end,p in segments(w,g):
        check(start==pos and p.stat().st_size==end-start,p)
        blob=p.read_bytes()
        full.update(blob)
        source.append(dict(group=g,start=start,end=end,sha256=digest(blob)))
        if start==0:
            check(end==CACHE and full.hexdigest()==prior['xz_prefix_sha256'],p)
        if g=='media' and end==EXTEND:
            check(full.hexdigest()==old2[g]['source_sha256'],p)
        for at in range(0,len(blob),1<<20):
            raw=stream.decompress(blob[at:at+(1<<20)])
            if offset==0:
                first=tar_first(raw)
                check((first.name,first.size)==(prior['member'],int(prior['member_bytes'])),first.name)
                base=first.offset_data+((first.size+511)//512)*512
            buf.extend(raw[max(0,base-offset):])
            offset+=len(raw)
        pos=end
    check(offset>=base+512, (g,'need more XZ',base-offset))
    member=tar_first(buf)
    check(member.name!=prior['member'] and member.name.endswith('.gz'),member.name)
    gz=bytes(buf[member.offset_data:member.offset_data+member.size])
    print(g,member.name,member.size,len(gz),'available gzip bytes',flush=True)
    check(gz.startswith(b'\x1f\x8b'),member.name)
    return dict(group=g,member=member.name,member_bytes=member.size,tar_offset=base+member.offset_data,
                source_bytes=pos,source_sha256=full.hexdigest(),
                gzip_bytes_available=len(gz),gzip_prefix_sha256=digest(gz)),gz


def unpack(g,w,t,source):
    row,blob=second(w,g,old1[g],source)
    probe=t/'prefix.gz'
    probe.write_bytes(blob)
    before=t/'raw.br'
    stats=decode(t/'reader',probe,before,LIMIT)
    n=stats['record_bytes']
    with gzip.open(probe,'rb') as f:
        data=f.read(n)
    check(len(data)==n and stats['instructions']==LIMIT,g)
    check(digest(data) not in prior_hashes,g)
    path=t/(g+'.gz')
    with path.open('wb') as out,gzip.GzipFile(filename='',fileobj=out,mode='wb',mtime=0,compresslevel=1) as gz:
        gz.write(data)
    check(gzip.decompress(path.read_bytes())==data,g)
    branch=t/(g+'.br')
    verified=decode(t/'reader',path,branch,0)
    payload=branch.read_bytes()
    check(verified==stats and before.read_bytes()==payload,g)
    check(len(payload)==9*stats['conditional'],g)
    last=warm=0
    pcset=set()
    for pc,i,taken in struct.iter_unpack('<IIB',payload):
        check(last<i<=LIMIT and taken<=1,g)
        warm+=i<=WARM
        pcset.add(pc)
        last=i
    check(warm==stats['warmup_conditional'] and len(pcset)==stats['cond_pc32'],g)
    row.update(stats,record_sha256=digest(data),input_bytes=path.stat().st_size,
               input_sha256=sha(path),br_sha256=sha(branch))
    return row


old1={r['group']:r for r in rows(ROOT/'external/reader.csv')}
old2={r['group']:r for r in rows(ROOT/'cbp-later/inputs.csv')}
prior_hashes={r['record_sha256'] for r in (*old1.values(),*old2.values())}


def index_check(w,g):
    # XZ footer's backward size counts aligned 4-byte words minus one.
    n=SIZES[g]
    start=n-65536
    p=w/'tails'/f'{g}.{start}.{n}'
    d=p.read_bytes()
    check(len(d)==65536 and d[-2:]==b'YZ',p)
    le=lambda b:int.from_bytes(b,'little')
    check(zlib.crc32(d[-8:-2])==le(d[-12:-8]),p)
    size=4*(1+le(d[-8:-4]))
    index=d[-12-size:-12]
    check(len(index)==size and index[:2]==b'\0\1',p)
    check(zlib.crc32(index[:-4])==le(index[-4:]),p)
    return dict(group=g,start=start,end=n,sha256=digest(d))


def csvtext(items):
    data=io.StringIO()
    writer=csv.DictWriter(data,fieldnames=items[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(items)
    return data.getvalue()


def inventory(records,source):
    check([r['group'] for r in records]==list(GROUPS),'groups')
    check(len({r['record_sha256'] for r in records})==len(GROUPS),'duplicate records')
    check(len({r['br_sha256'] for r in records})==len(GROUPS),'duplicate branch streams')
    check(sum(int(r['end'])-int(r['start']) for r in source)<=950_000_000,'budget')
    check({r['group'] for r in source}==set(GROUPS),'ranges')
    for r in records:
        g=r['group']
        check(old1[g]['member']==old2[g]['member']!=r['member'],g)
        check(int(r['instructions'])==LIMIT and 0<int(r['warmup_conditional'])<int(r['conditional']),g)
        check(int(r['tar_offset'])%512==0 and int(r['tar_offset'])>int(old1[g]['member_bytes']),g)
        check(0<int(r['gzip_bytes_available'])<=int(r['member_bytes']),g)
        check(r['record_sha256'] not in prior_hashes,g)
        for digest_row in [r,*[s for s in source if s['group']==g]]:
            for k,v in digest_row.items():
                if k.endswith('sha256'):
                    check(len(v)==64 and bytes.fromhex(v).hex()==v,g)
        chunks=[s for s in source if s['group']==g]
        check(chunks[0]['sha256']==old1[g]['xz_prefix_sha256'],g)
        pos=0
        for chunk in chunks[:-1]:
            check(pos==int(chunk['start'])<int(chunk['end']),g)
            pos=int(chunk['end'])
        check(pos==int(r['source_bytes'])<SIZES[g]-65536,g)
        check(int(chunks[-1]['start'])==SIZES[g]-65536 and int(chunks[-1]['end'])==SIZES[g],g)
    print('Verified inventory',len(records)*LIMIT,'records,',len(records)*WARM,'warm-up')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,nargs='?')
    parser.add_argument('cbp',type=Path,nargs='?')
    opts=parser.parse_args()
    manifest=rows(HERE/'inputs.csv')
    chunks=rows(HERE/'ranges.csv')
    inventory(manifest,chunks)
    if not opts.work and not opts.cbp:
        print('Manifest checks only. Supply WORK CBP for full offline extraction.')
        return
    if not (opts.work and opts.cbp):
        parser.error('supply both WORK and CBP')
    w=opts.work.resolve()
    for sub in ('windows','branches'):
        (w/sub).mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=w) as tmp:
        t=Path(tmp)
        compile_reader(opts.cbp.resolve(),t/'reader')
        for expected in manifest:
            g=expected['group']
            parts=[]
            r=unpack(g,w,t,parts)
            parts.append(index_check(w,g))
            check(csvtext(parts)==csvtext([s for s in chunks if s['group']==g]),(g,'range hash'))
            # Gzip encoder output can vary across zlib releases.
            for k,v in expected.items():
                if k not in ('input_bytes','input_sha256'):
                    check(str(r[k])==v,(g,k,r[k],v))
            if r['input_sha256']!=expected['input_sha256']:
                print(g,'gzip encoding differs, raw bytes and branch stream verified',file=sys.stderr)
            else:
                check(r['input_bytes']==int(expected['input_bytes']),g)
            for sub,ext in [('windows','.gz'),('branches','.br')]:
                src=t/(g+ext)
                dst=w/sub/src.name
                if dst.exists():
                    if ext=='.gz':
                        check(digest(gzip.decompress(dst.read_bytes()))==r['record_sha256'],dst)
                    else:
                        check(sha(dst)==r['br_sha256'],dst)
                else:
                    src.rename(dst)
    print('Full offline extraction and dual-reader verification passed.')


if __name__=='__main__':
    main()
