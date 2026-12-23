from pathlib import Path
import csv,sys,subprocess,hashlib
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'branches'))
from simref import cases
def traces(group):
    if group in ('cbp','cbp_extra'):
        for r in csv.DictReader((root/'inputs'/(group+'_windows.csv')).open()):
            if int(r['window']):continue
            p=root/'scratch/traces'/group/r['path']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==r['gzip_sha256']
            yield p,p.stem,0,2400000,400000
    else:
        for name,p,w,c,digest,m in cases(group):
            n=min(c,1800000)
            yield p,name,w,n,n//6
def run(suites):
    exe=here/'census.tmp'
    subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall','-Deval_reference','-Wno-sign-compare','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(here.parent/'absent/.stage'),'-I'+str(root/'branches'),'-I/opt/homebrew/opt/zstd/include','-I/opt/homebrew/opt/xz/include','-L/opt/homebrew/opt/xz/lib',here/'census.cc','-L/opt/homebrew/opt/zstd/lib','-lzstd','-llzma','-lz','-o',exe],check=True)
    for suite in suites:
        dest=here/(suite+'.csv')
        with dest.with_suffix('.tmp').open('w')as f:
            header=None
            for args in traces(suite):
                out=subprocess.check_output([exe,*map(str,args)],text=True)
                h,body=out.split('\n',1)
                if header is None:print(h,file=f);header=h
                assert h==header and body.strip()
                f.write(body);f.flush()
        dest.with_suffix('.tmp').replace(dest)
        print(suite,flush=True)
if __name__=='__main__':run(sys.argv[1:]or ['cbp','cbp_extra','spec26','server','gtrace_v2','spec'])
