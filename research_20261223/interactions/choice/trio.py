from pathlib import Path
import csv,hashlib,subprocess,sys
here=Path(__file__).resolve().parent
other=here.parent/'merge'
exe=here/'trio.exe.tmp'
subprocess.run(['clang++','-std=c++20','-O3','-Wall',here/'trio.cc',here/'trio.S','-lz','-o',exe],check=True)
seed=int(sys.argv[1])if len(sys.argv)>1 else 4408
with (here/f'trio{seed}.csv').open('w')as out:
    h=None
    for r in csv.DictReader((other/'graphs.csv').open()):
        p=other/'.tmp'/(r['graph']+'.txt.gz')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        header,body=subprocess.check_output([exe,p,r['graph'],str(seed)],text=True).split('\n',1)
        if h is None:print(header,file=out);h=header
        assert header==h
        out.write(body);out.flush()
