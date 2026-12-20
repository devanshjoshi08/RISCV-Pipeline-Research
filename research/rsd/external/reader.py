"""Decode local CBP archive prefixes and compare with the official reader. No downloads."""
import argparse
import csv
import gzip
import hashlib
import io
import lzma
import os
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
import tempfile

HERE=Path(__file__).resolve().parent
PIN='607496629452740887dc1b90a46834cc90dda1e0'
GROUPS=('int','fp','media','compress','infra','web')
EXAMPLES={'fp':(997741,111265),'int':(997301,128874)}
LIMIT=2_400_000
WARM=400_000
FIELDS=('instructions conditional warmup_conditional record_bytes '
        'pc64 pc32 pc_high pc_collision_groups pc_unaligned '
        'cond_pc64 cond_pc32 cond_pc_high cond_pc_collision_groups cond_pc_unaligned').split()


def check(ok,detail):
    if not ok:
        raise ValueError(detail)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def first_member(path):
    xz=path.read_bytes()
    check(len(xz)==25_165_824,path)
    # Intentional partial archive. Only consume the available first file bytes.
    stream=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    prefix=stream.decompress(xz, max_length=64*1024*1024)
    with tarfile.open(fileobj=io.BytesIO(prefix),mode='r:') as archive:
        member=next(x for x in archive if x.isfile())
    check(member.name.endswith('.gz'),member.name)
    blob=prefix[member.offset_data:member.offset_data+member.size]
    check(blob.startswith(b'\x1f\x8b'),member.name)
    return member.name, member.size, blob, digest(xz)


def convert(cbp,inputs,out,t):
    tool=t/'read'
    lib=cbp/'lib'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-O2','-DGZSTREAM_NAMESPACE=gz',
                    '-I'+str(lib),HERE/'reader.cpp',lib/'gzstream.cc','-lz','-o',tool],check=True)
    records=[]
    for label in ('sample_fp','sample_int',*GROUPS):
        example=label.startswith('sample_')
        if example:
            case=label[7:]
            name=f'sample_traces/{case}/sample_{case}_trace.gz'
            blob=(cbp/name).read_bytes()
            size,archive_sha=len(blob),''
        else:
            name,size,blob,archive_sha=first_member(inputs/(label+'.xz'))
        source=t/'member.gz'
        source.write_bytes(blob)
        result=t/'selection.br'
        run=subprocess.run([tool,source,result,'0' if example else str(LIMIT)],
                           text=True,capture_output=True)
        check(run.returncode==0,(label,run.stderr,run.stdout))
        stats,=[x.split()[1:] for x in run.stdout.splitlines() if x.startswith('STATS ')]
        row=dict(zip(FIELDS,map(int,stats),strict=True))
        n=row['instructions']
        if example:
            check((n,row['conditional'])==EXAMPLES[case],label)
        else:
            check(n==LIMIT,label)
        with gzip.open(source,'rb') as gz:
            data=gz.read(row['record_bytes'])
            check(len(data)==row['record_bytes'],label)
            if example:
                check(gz.read(1)==b'',label) # sample trailers are present
        payload=result.read_bytes()
        check(len(payload)==9*row['conditional'],label)
        previous=warm=0
        unique=set()
        for pc,ordinal,taken in struct.iter_unpack('<IIB',payload):
            check(previous<ordinal<=n and taken in (0,1),label)
            unique.add(pc)
            previous=ordinal
            warm+=ordinal<=WARM
        check(len(unique)==row['cond_pc32'] and warm==row['warmup_conditional'],label)
        records.append(dict(group=label,member=name,member_bytes=size,gzip_bytes_available=len(blob),
                            **row,xz_prefix_sha256=archive_sha,gzip_prefix_sha256=digest(blob),
                            record_sha256=digest(data),br_sha256=digest(payload)))
        if not example:
            final=out/(label+'.br')
            if final.exists():
                check(final.read_bytes()==payload,(final,'existing file differs'))
            else:
                with final.open('xb') as f:
                    f.write(payload)
        print('Checked',label,n,'records and',row['conditional'],'conditional branches',file=sys.stderr,flush=True)
        del blob,data,payload
    return records


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cbp',type=Path)
    p.add_argument('prefixes',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    cbp=args.cbp.resolve()
    rev=subprocess.check_output(['git','-C',cbp,'rev-parse','HEAD'],text=True).strip()
    check(rev==PIN,(rev,PIN))
    subprocess.run(['git','-C',cbp,'diff','--exit-code','HEAD','--','lib','sample_traces'],check=True)
    args.out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(prefix='reader-temp.',dir=HERE) as tmp:
        rows=convert(cbp,args.prefixes,args.out,Path(tmp))
    writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__=='__main__':
    main()
