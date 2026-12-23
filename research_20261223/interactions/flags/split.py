import sys,subprocess,csv,os
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent
sys.path.insert(0,str(src/'splitfill'))
from run import inputs
mode='split'
exe=here/(mode+'.exe.tmp')
subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall','-Deval_reference','-Wno-sign-compare','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(src/'absent/.stage'),'-I'+str(src.parent/'branches'),'-I/opt/homebrew/opt/zstd/include','-I/opt/homebrew/opt/xz/include','-L/opt/homebrew/opt/xz/lib',here/(mode+'.cc'),'-L/opt/homebrew/opt/zstd/lib','-lzstd','-llzma','-lz','-o',exe],check=True)
os.environ['WA_CACHE']='2'


import tempfile
p,name,typ,n,w=next(t for t in inputs('cbp')if t[1]=='fp_1_0')
with tempfile.TemporaryDirectory(dir=here)as td:
    out=''
    for mode in ('baseline','gap','left','right'):
        s=subprocess.check_output([exe,p,Path(td)/'case.gz',mode],text=True)
        out+=s if not out else s.split('\n',1)[1]
(here/'split.csv').write_text(out)
print(out)
