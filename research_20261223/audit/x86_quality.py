#!/usr/bin/env python3
"""Audit fields and consistency on a bounded number of complete records per x86 trace."""
from pathlib import Path
import argparse,csv,hashlib,sys,tempfile,subprocess
HERE=Path(__file__).resolve().parent
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parent/'scratch'/'traces')
    parser.add_argument('--zstd',type=Path,default=Path('/opt/homebrew/opt/zstd'))
    parser.add_argument('--limit',type=int,default=1000000)
    parser.add_argument('--groups',nargs='+',default=['spec26','server'])
    a=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        exe=Path(tmp)/'check'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra',HERE/'x86_quality.cpp','-I'+str(a.zstd/'include'),'-L'+str(a.zstd/'lib'),'-lzstd','-lz','-o',exe],check=True)
        w=None
        for group in a.groups:
            v2=group=='spec26'
            for path in sorted((a.root/group).glob('*.0-16.'+('zstprefix' if v2 else 'gzprefix'))):
                row={'group':group,'trace':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
                data=subprocess.check_output([exe,'2' if v2 else '1',path,str(a.limit)],text=True)
                row.update(dict(kv.split('=') for kv in data.split()))
                if not w:
                    w=csv.DictWriter(sys.stdout,fieldnames=row,lineterminator='\n');w.writeheader()
                w.writerow(row)
                sys.stdout.flush()
                print(path.stem,row['n'],'cond',row['cond'],'bad RAW bytes',row['raw_bad'],'bad FT',row['bad_ft'],file=sys.stderr)
        if w is None:raise ValueError('No input traces')
if __name__=='__main__':main()
