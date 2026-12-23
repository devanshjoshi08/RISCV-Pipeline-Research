"""Generate compact comparison records, content held only in ignored scratch."""
from pathlib import Path
import csv,os,subprocess,hashlib,sys,argparse
D=Path(__file__).resolve().parent
ROOT=D.parent
S=ROOT/'scratch/rank'
def build():
    S.mkdir(exist_ok=True,parents=True)
    src=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/'cbp2016_tage_sc_l_192kb.h'
    if hashlib.sha256(src.read_bytes()).hexdigest()!='2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87':
        raise ValueError('CBP25 607496629452740887dc1b90a46834cc90dda1e0 reference required')
    orig='(PC >> (abs (logg[bank] - bank) + 1))'
    code=src.read_text()
    if code.count(orig)!=1:raise ValueError(src)
    (S/'ref.h').write_text(code.replace(orig,'(PC >> ((abs (logg[bank] - bank) + 1) & 31))').replace('#define PRINTSIZE','// #define PRINTSIZE'))
    exe=S/'collect';home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-Deval_reference','-I'+str(S),'-I'+home+'/include',D/'collect.cc','-lz','-o',exe],check=True)
    return exe
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--members',nargs='*',default=['0'])
    p.add_argument('--chunks',nargs='*',default=['0'])
    p.add_argument('--delay',type=int,default=64)
    a=p.parse_args()
    exe=build()
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('case n ncond discontinuities cond miss flag flag_m pair pair_m unequal unequal_m'.split()+[f'{k}{lag}' for lag in (4,16,32,64,128) for k in ('part','part_m','both','both_m')])
    for r in csv.DictReader((ROOT/'inputs/cbp_windows.csv').open()):
        if r['member'] not in a.members or r['window'] not in a.chunks:continue
        path=ROOT/'scratch/traces/cbp'/r['path']
        row=subprocess.check_output([exe,path,S/(path.stem+'.dat'),path.stem,str(a.delay),'800000'],text=True).strip().splitlines()[-1].split(',')
        if len(row)!=32 or int(row[2])!=int(r['conditional']):raise ValueError(row)
        out.writerow(row);sys.stdout.flush()
if __name__=='__main__':main()
