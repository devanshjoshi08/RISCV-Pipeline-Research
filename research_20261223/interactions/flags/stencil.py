import sys,subprocess,csv,os
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent
sys.path.insert(0,str(src/'splitfill'))
from run import inputs
mode='stencil'
exe=here/(mode+'.exe.tmp')
subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall','-Deval_reference','-Wno-sign-compare','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(src/'absent/.stage'),'-I'+str(src.parent/'branches'),'-I/opt/homebrew/opt/zstd/include','-I/opt/homebrew/opt/xz/include','-L/opt/homebrew/opt/xz/lib',here/(mode+'.cc'),'-L/opt/homebrew/opt/zstd/lib','-lzstd','-llzma','-lz','-o',exe],check=True)
os.environ['WA_CACHE']='2'

import hashlib
dest=here/'stencil.csv'
with dest.with_suffix('.tmp').open('w')as f:
    header=None
    for row in csv.DictReader((src.parent/'inputs/cbp_windows.csv').open()):
        if not row['path'].startswith('fp_1_'):continue
        p=src.parent/'scratch/traces/cbp'/row['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['gzip_sha256']
        out=subprocess.check_output([exe,p,p.stem,'2400000','400000'],text=True)
        h,body=out.split('\n',1)
        if header is None:print(h,file=f);header=h
        assert h==header and body.strip()
        f.write(body);f.flush()
dest.with_suffix('.tmp').replace(dest)
