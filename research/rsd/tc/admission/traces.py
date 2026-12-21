"""Replay the same training policy at three capacities on both correct streams."""
from pathlib import Path
import hashlib,subprocess,sys,csv,os,struct,shutil
here=Path(__file__).resolve().parent
rsd=here.parents[1]
out,x86,rv=[Path(x).resolve() for x in sys.argv[1:]]
out.mkdir()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
programs={}
for r in read(here.parent/'regions/manifest.csv'):
    path=x86/(r['program']+'.br')
    assert digest(path)==r['br_sha256']
    programs[r['program']]=path
assert len(programs)==57
apps={}
for r in read(here.parent/'transfer/audit.csv'):
    path=rv/(r['program']+'.trace')
    assert digest(path)==r['pc_outcome_sha256']
    target=out/(r['program']+'.br')
    with target.open('wb') as f:
        for i,line in enumerate(path.read_text().splitlines(),1):
            pc,y=map(int,line.split())
            f.write(struct.pack('<IIB',pc,i,y))
    assert i==int(r['conditional'])
    apps[r['program']]=target
assert len(apps)==8
def do(*args,**kw):subprocess.run(args,cwd=out,check=True,**kw)
driver=(rsd/'e28/study.cpp').read_text()
def change(a,b):
    global driver
    assert driver.count(a)==1
    driver=driver.replace(a,b)
change('#include "capacity.hpp"','#include "policy.hpp"\n#include "union.hpp"')
change('    if(mode==31)', '    static const PhaseUnion p(30,22,4096);\n    if(mode==38)return p.next(h,y);\n    if(mode==31)')
change('assert(argc>2);','assert(argc>3);')
change('for(int i=2;','for(int i=3;')
change('for(U m:{30,31,32,35,37})','for(U m:{unsigned(std::stoul(argv[2]))})')
change('for(U d:{0,16}){','for(U d:{0,16}){ if (warm==0 && d) continue;')
(out/'driver.cpp').write_text(driver)
do(sys.executable,'-B',rsd/'e28/generate.py',out/'clean.hpp')
for variant,stem,env in [('ordinary','patch','EXIT_TRAIN'),('exit','patch','EXIT_TRAIN'),('back','fallback','EXIT_FALLBACK')]:
    if variant!='exit':
        (out/'direction.cpp').write_text('#include "tage.hpp"\nextern "C" void e22_report(){\n}\n')
        for f in ('tage','reduced','hyst'):shutil.copyfile(out/'clean.hpp',out/(f+'.hpp'))
        do(sys.executable,'-B',here/(stem+'.py'))
        (out/'policy.hpp').write_text((out/'direction.cpp').read_text().split('extern "C"')[0])
        do('c++','-std=c++17','-O3','-Wall','-Werror','-I',rsd/'e28','-I',here.parent/'theory','driver.cpp','-o','replay')
    for m in ['30','38']:
        for group,warm,inputs in [('x86','500000',programs),('rv','0',apps)]:
            p=out/f'{group}-{variant}-{m}.csv'
            with p.open('w') as f:do('./replay',warm,m,*sorted(inputs.values()),env={**os.environ,env:'0' if variant=='ordinary' else m},stdout=f)
            rows=read(p)
            assert len(rows)==len(inputs)*(3 if warm=='0' else 6)
            if group=='x86' and variant=='ordinary':
                assert rows==[r for r in read(here.parent/'regions/middle.csv') if r['mode']==m]
            print(p.name,len(rows),flush=True)
with (out/'traces.csv').open('w') as dest:
    writer=csv.DictWriter(dest,fieldnames=['group','policy',*rows[0]],lineterminator='\n')
    writer.writeheader()
    for p in sorted(out.glob('*-*.csv')):
        g,v,m=p.stem.split('-')
        for r in read(p):writer.writerow(dict(group=g,policy=v,**r))
