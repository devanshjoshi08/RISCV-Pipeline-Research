"""Validate and score new programs under the frozen SoomRV contrast plan."""
import sys,csv,importlib.util
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'loop'))
from score import s,modes,pairs,grid
s.inputs=list(csv.DictReader((here.parent/'newapps/manifest.csv').open()))
s.programs=ps=[r['program'] for r in s.inputs]
s.cohort={p:'new9' for p in ps}
assert len(set(ps))==len(ps)==9
if sys.argv[1]=='pack':
    spec=importlib.util.spec_from_file_location('pack',here.parent/'core/archive.py')
    pack=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pack)
    pack.programs=ps
    src,dest=map(Path,sys.argv[2:4])
    for folder,name,ms in [('anchors','native',['native']),('grid','sim',list(s.p12)),('guard','guard',modes)]:
        pack.archive(src/folder,dest/(name+'.tar.xz'),ms)
    sys.exit()
data=s.read(here,'native',['native'])
data.update(s.read(here,'sim',s.p12))
extra=list(grid(here/'guard.tar.xz',modes,ps,data,{}))
s.validate(data)
refs={r['program']:int(r['taken']) for r in csv.DictReader((here.parent/'newapps/unicorn.csv').open())}
assert set(refs)==set(ps)
expected={p:{} for p in ps}
for r in csv.DictReader((here.parent/'newapps/sites.csv').open()):
    expected[r['program']][int(r['pc'])]=(int(r['count']),int(r['taken']))
assert sum(map(len,expected.values()))==601
for (p,m),(_,_,sites) in data.items():
    assert expected[p]=={k:v[:2] for k,v in sites.items()}
    assert sum(v[1] for v in sites.values())==refs[p]
allpairs=[('joint','raw'),('long','raw'),('projection','raw'),('joint','long'),('joint','projection')]+pairs
if sys.argv[1]=='counts':s.emit(extra)
else:s.report(data,list(s.p12)+modes,allpairs,sys.argv[1],['new9'])
