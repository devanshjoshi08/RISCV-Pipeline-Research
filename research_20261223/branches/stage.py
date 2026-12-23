"""Compile a standalone predictor diagnostic with an unmodified upstream source tree."""
from pathlib import Path
import os,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parent
def stage(stem,extra=(),flags=(),shape="base",edit=None):
    src=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/'cbp2016_tage_sc_l_192kb.h'
    temp=ROOT/'temp'
    shapes={
      'base':{},
      'small':{'#define LOGB 18':'#define LOGB 17'},
      'large':{'#define NBANKLOW 10':'#define NBANKLOW 12','#define NBANKHIGH 20':'#define NBANKHIGH 23'},
    }
    if shape!='base':temp=temp/shape
    if edit:temp=temp/stem
    temp.mkdir(exist_ok=True,parents=True)
    if hashlib.sha256(src.read_bytes()).hexdigest()!='2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87':
        raise ValueError('Need 192 KiB predictor from https://github.com/ramisheikh/cbp2025 at 607496629452740887dc1b90a46834cc90dda1e0')
    code=src.read_text()
    old='(PC >> (abs (logg[bank] - bank) + 1))'
    assert code.count(old)==1
    code=code.replace(old,'(PC >> ((abs (logg[bank] - bank) + 1) & 31))')
    for old,new in shapes[shape].items():
        assert code.count(old)==1
        code=code.replace(old,new)
    if edit:code=edit(code)
    (temp/'ref.h').write_text(code.replace('#define PRINTSIZE','// #define PRINTSIZE'))
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cmd=[os.getenv('CXX','c++'),'-std=c++20','-Deval_reference','-fwrapv','-O3','-Wall','-Wno-unused-variable','-Wno-unused-but-set-variable','-Wno-sign-compare','-I'+home+'/include','-L'+home+'/lib','-I'+str(temp),*flags,ROOT/(stem+'.cc'),*extra,'-lz','-lzstd','-llzma','-o',temp/stem]
    subprocess.run(cmd,check=True,cwd=ROOT)
    return temp/stem
if __name__=='__main__':stage(sys.argv[1],flags=sys.argv[2:])
