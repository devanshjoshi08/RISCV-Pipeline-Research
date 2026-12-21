"""Validate earlier byte boundaries, repackage complete later records and recheck to EOF."""
from pathlib import Path
import argparse
import csv
import gzip
import io
import lzma
import re
import subprocess
import sys
import tarfile
import zlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'external'))
from reader import check, digest, GROUPS, FIELDS, LIMIT, first_member

CAP=48_000_000
CACHED=25_165_824


def extend(label,work,data,ref):
    target=work/(label+'.part')
    if not target.exists():
        url=f'https://zenodo.org/records/15883615/files/{label}.tar.xz'
        headers=work/(label+'.headers')
        subprocess.run(['curl','--fail','--silent','--show-error','--location','--max-time','120',
                        '--range',f'{CACHED}-{CAP-1}','--max-filesize',str(CAP-CACHED),
                        '--dump-header',headers,'-o',target,url],check=True)
    headers=work/(label+'.headers')
    fields=[line for line in headers.read_text().splitlines()
            if line.lower().startswith(('http/','content-length:','content-range:'))]
    headers.write_text('\n'.join(fields)+'\n')
    check(re.search(rf'(?i)content-range:\s*bytes {CACHED}-{CAP-1}/', (work/(label+'.headers')).read_text()),label)
    data+=target.read_bytes()
    check(len(data)==CAP,label)
    raw=lzma.LZMADecompressor().decompress(data,max_length=128*1024*1024)
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tar:
        member=next(m for m in tar if m.isfile())
    check(member.name==ref['member'] and member.size==int(ref['member_bytes']),label)
    return raw[member.offset_data:member.offset_data+member.size],digest(data)


def pack(data,path):
    with path.open('wb') as out,gzip.GzipFile(filename='',fileobj=out,mode='wb',mtime=0,compresslevel=1) as gz:
        gz.write(data)


def decode(work,source,target,limit):
    result=subprocess.run([work/'read',source,target,str(limit)],text=True,capture_output=True)
    if result.returncode:
        return None,result.stderr.strip()
    row,=[line for line in result.stdout.splitlines() if line.startswith('STATS ')]
    return dict(zip(FIELDS,map(int,row.split()[1:]),strict=True)),''


def attempt(group,ref,xz,work,event):
    member,size,blob,sha=first_member(xz)
    check((member,size,sha,digest(blob))==(ref['member'],int(ref['member_bytes']),
          ref['xz_prefix_sha256'],ref['gzip_prefix_sha256']),group)
    first_end=int(ref['record_bytes'])
    probe=work/f'{group}.probe.gz'
    before=work/f'{group}.before.br'
    target=work/'windows'/f'{group}.gz'
    branch=work/'branches'/f'{group}.br'
    for n in (CACHED,CAP):
        if n>CACHED:
            blob,sha=extend(group,work,xz.read_bytes(),ref)
        decoded=zlib.decompressobj(31).decompress(blob)
        check(digest(decoded[:first_end])==ref['record_sha256'],group)
        data=decoded[first_end:]
        del decoded
        pack(data,probe)
        stats,reason=decode(work,probe,before,LIMIT)
        if stats is None:
            event(group,n,'incomplete',reason)
            check(any(token in reason for token in ('short record','incomplete official record',
                                                   'insufficient compressed trace prefix')),(group,reason))
            continue
        count=stats['record_bytes']
        check(stats['instructions']==LIMIT and len(data)>=count and stats['cond_pc_unaligned']==0,group)
        pack(data[:count],target)
        check(gzip.decompress(target.read_bytes())==data[:count],group)
        verified,reason=decode(work,target,branch,0)
        check(verified==stats and before.read_bytes()==branch.read_bytes(),(group,reason,verified,stats))
        event(group,n,'verified','')
        return dict(group=group,member=member,source_bytes=n,source_sha256=sha,
                    prior_bytes=first_end,**stats,record_sha256=digest(data[:count]),
                    input_bytes=target.stat().st_size,input_sha256=digest(target.read_bytes()),
                    br_sha256=digest(branch.read_bytes()))
    raise ValueError('insufficient records at maximum range')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('prefixes',type=Path)
    parser.add_argument('--groups',nargs='+',choices=GROUPS,default=GROUPS)
    args=parser.parse_args()
    w=args.work.resolve()
    for name in ('windows','branches'):
        (w/name).mkdir(exist_ok=True)
    with (ROOT/'external/reader.csv').open() as f:
        refs={r['group']:r for r in csv.DictReader(f)}
    rows=[]
    with (w/'attempts.csv').open('a',newline='') as log:
        writer=csv.writer(log,lineterminator='\n')
        if log.tell()==0:
            writer.writerow(['group','source_bytes','status','details'])
        def event(*fields):
            print(*fields,file=sys.stderr,flush=True)
            writer.writerow(fields)
            log.flush()
        for group in args.groups:
            try:
                rows.append(attempt(group,refs[group],args.prefixes/(group+'.xz'),w,event))
            except Exception as e:
                event(group,'','failed',str(e))
    if rows:
        writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    check(len(rows)==len(args.groups),'one or more cases failed')


if __name__=='__main__':
    main()
