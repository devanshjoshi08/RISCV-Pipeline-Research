from pathlib import Path
import time,csv,hashlib,subprocess,os,sys
here=Path(__file__).resolve().parent
root=here.parent/'merge'
exe=here/'relax.tmp'
subprocess.run(['clang++','-std=c++20','-Wall','-fwrapv','-O3',here/'relax.cc','-lz','-I'+os.environ.get('CBP','/tmp/rsd-e18/cbp'),'-I/opt/homebrew/opt/xz/include','-L/opt/homebrew/opt/xz/lib','-llzma','-o',exe],check=True)
start=time.monotonic()
out=here/sys.argv[1]
temp=out.with_suffix('.csv.tmp')
header=None
with temp.open('w') as f:
 for row in csv.DictReader((root/'graphs.csv').open()):
    name=row['graph'];
    if os.environ.get('ONLY') and not name.startswith(os.environ['ONLY']):continue
    p=root/'.tmp'/(name+'.txt.gz')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    for arg in sys.argv[2:]:
        r=subprocess.check_output([exe,p,name,*arg.split(':'),'1200000'],text=True)
        h,rows=r.split('\n',1)
        if not header:print(h,file=f);header=h
        assert header==h
        f.write(rows);f.flush()
        print(round(time.monotonic()-start,2),name,arg,flush=True)
temp.replace(out)
