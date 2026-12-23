import sys,subprocess,csv,os
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent
sys.path.insert(0,str(src/'splitfill'))
from run import inputs
mode=sys.argv[1] if len(sys.argv)>1 else 'fast'
exe=here/(mode+'.tmp')
subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall','-Deval_reference','-Wno-sign-compare','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(src/'absent/.stage'),'-I'+str(src.parent/'branches'),'-I/opt/homebrew/opt/zstd/include','-I/opt/homebrew/opt/xz/include','-L/opt/homebrew/opt/xz/lib',here/(mode+'.cc'),'-L/opt/homebrew/opt/zstd/lib','-lzstd','-llzma','-lz','-o',exe],check=True)
os.environ['WA_CACHE']='2'
for suite in ('cbp','cbp_extra'):
    dest=here/(('sites' if 'SITES'in os.environ else mode)+'_'+suite+'.csv')
    with dest.with_suffix('.tmp').open('w')as f:
        header=None
        for args in inputs(suite):
            if len(sys.argv)>2 and args[1]not in sys.argv[2:]:continue
            out=subprocess.check_output([exe,*args],text=True)
            h,body=out.split('\n',1)
            if header is None:print(h,file=f);header=h
            assert h==header and (body.strip()or 'SITES'in os.environ)
            f.write(body);f.flush()
    dest.with_suffix('.tmp').replace(dest if len(sys.argv)<=2 else dest.with_suffix('.pilot.csv'))
