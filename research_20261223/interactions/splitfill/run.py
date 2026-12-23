import csv,hashlib,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[1]
def inputs(suite):
    if suite.startswith('cbp'):
        manifest=suite+'_windows.csv'
    elif suite=='spec26':manifest='spec26_prefix.csv'
    else:manifest=suite+'.csv'
    with (base/'inputs'/manifest).open()as f:rows=list(csv.DictReader(f))
    for r in rows:
        if 'window'in r and r['window']!='0':continue
        p=base/'scratch/traces'/suite/r['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r.get('gzip_sha256',r.get('sha256'))
        yield (p,p.stem,'cbp','2400000','400000') if 'window'in r else (p,r['name'],'v2','1800000','300000')
def run(src,suites):
    exe=here/(src+'.tmp')
    subprocess.run(['clang++','-std=c++20','-O3','-Wall','-I/opt/homebrew/opt/zstd/include',here/(src+'.cc'),'-L/opt/homebrew/opt/zstd/lib','-lzstd','-lz','-o',exe],check=True)
    for suite in suites:
        p=here/(src+'_'+suite+'.csv');tmp=p.with_suffix('.tmp')
        with tmp.open('w')as f:
            header=None
            for args in inputs(suite):
                out=subprocess.check_output([exe,*args],text=True)
                h,body=out.split('\n',1)
                if header is None:print(h,file=f);header=h
                assert h==header and body.strip()
                f.write(body);f.flush()
        tmp.replace(p);print(p.name,flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
