"""Turn the six partial gzip members into complete, hash-checked CBP inputs."""
from pathlib import Path
import argparse
import csv
import gzip
import io
import sys
import zlib

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'external'))
import reader


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefixes', type=Path)
    parser.add_argument('destination', type=Path)
    args=parser.parse_args()
    args.destination.mkdir(parents=True,exist_ok=True)
    with (HERE.parent/'external/reader.csv').open() as f:
        refs={r['group']:r for r in csv.DictReader(f)}
    results=[]
    for group in reader.GROUPS:
        ref=refs[group]
        name,size,blob,archive=reader.first_member(args.prefixes/(group+'.xz'))
        reader.check((name,size,len(blob),archive,reader.digest(blob))==
                     (ref['member'],int(ref['member_bytes']),int(ref['gzip_bytes_available']),
                      ref['xz_prefix_sha256'],ref['gzip_prefix_sha256']),group)
        with gzip.open(io.BytesIO(blob),'rb') as f:
            data=f.read(int(ref['record_bytes']))
        reader.check(int(ref['instructions'])==reader.LIMIT and
                     len(data)==int(ref['record_bytes']) and reader.digest(data)==ref['record_sha256'],group)
        target=args.destination/(group+'.gz')
        with target.open('xb') as out, gzip.GzipFile(filename='',mode='wb',compresslevel=1,
                                                   fileobj=out,mtime=0) as gz:
            gz.write(data)
        packed=target.read_bytes()
        reader.check(gzip.decompress(packed)==data,group)
        results.append(dict(group=group,member=name,instructions=reader.LIMIT,
            record_bytes=len(data),record_sha256=reader.digest(data),input_bytes=len(packed),
            input_sha256=reader.digest(packed),zlib=zlib.ZLIB_RUNTIME_VERSION))
        del data,packed,blob
    w=csv.DictWriter(sys.stdout,fieldnames=results[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(results)


if __name__=='__main__':
    main()
