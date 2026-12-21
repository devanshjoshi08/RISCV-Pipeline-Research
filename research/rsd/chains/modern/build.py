"""Build the pinned large predictor and the published Cambridge implementation out of tree."""
from pathlib import Path
import sys,subprocess,shutil,hashlib,tarfile
engine,archive,dest=[Path(v).resolve() for v in sys.argv[1:]]
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7d59ed358f489bb13700ff972d09680680506d801599dfb4767479cf3ece3236'
dest.mkdir()
with tarfile.open(archive) as bundle:bundle.extractall(dest,filter='data')
src=dest/'cbp2025-pip'
for name in ['large','pip']:
    out=dest/name
    shutil.copytree(engine,out)
    f='cond_branch_predictor_interface.cc'
    options=[]
    files=[f]
    if name=='large':
        assert (out/f).read_text().count('"cbp2016_tage_sc_l.h"')==1
        (out/f).write_text((out/f).read_text().replace('"cbp2016_tage_sc_l.h"','"cbp2016_tage_sc_l_192kb.h"'))
    else:
        shutil.copytree(src/'idioms',out/'idioms')
        for file in [f,'cbp2016_tage_sc_l.h','my_cond_branch_predictor.h','LICENCE']:
            shutil.copyfile(src/file,out/file)
        files+=sorted((out/'idioms').glob('[a-z]*.cc'))
        options=['-DNDEBUG']
    with (out/'contest.log').open('wb') as log:
        subprocess.run(['c++','-O3','-std=c++17',*options,*files,'lib/libcbp.a','-lz','-o','test'],
                       cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Built',name,flush=True)
