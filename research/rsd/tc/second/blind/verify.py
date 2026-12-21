"""Confirm frozen projected-age test independently of earlier scores and applications."""
import csv,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'quant'))
from analyze import decode,arms,s,pack,grid,unpack,correlate
from score import modes,pairs
folder=here.parent/'finalapps'
def main():
    s.inputs=list(csv.DictReader((folder/'manifest.csv').open()))
    ps=s.programs=pack.programs=[r['program'] for r in s.inputs]
    s.cohort={p:'confirmation' for p in ps}
    assert len(set(ps))==len(ps)>0
    for other in ['inputs','newapps']:
        assert not set(ps).intersection(r['program'] for r in csv.DictReader((here.parent/other/'manifest.csv').open()))
    if sys.argv[1]=='pack':
        source,dest=map(Path,sys.argv[2:])
        for tag,ms in [('native',['native']),('sim',list(s.p12)),('guard',modes),('q',arms[:2]),('qloop',arms[2:])]:
            pack.archive(source/tag,dest/(tag+'.tar.xz'),ms)
        return
    data=s.read(here,'native',['native'])
    data.update(s.read(here,'sim',s.p12))
    events=list(grid(here/'guard.tar.xz',modes,ps,data,{}))
    for k,ms in [('q',arms[:2]),('qloop',arms[2:])]:
        for (p,m),buf in unpack(here/(k+'.tar.xz'),ps,ms):
            data[p,m]=correlate(data[p,'native'][1],decode(buf,m,events,p))
    assert len(data)==15*len(ps) and len(events)==8*len(ps)
    s.validate(data)
    expected={p:{} for p in ps}
    for r in csv.DictReader((folder/'sites.csv').open()):
        expected[r['program']][int(r['pc'])]=(int(r['count']),int(r['taken']))
    for (p,m),(_,_,sites) in data.items():
        assert expected[p]=={k:v[:2] for k,v in sites.items()},(p,m)
    tests=[(a,b) for a in arms[2:] for b in ['both','exit','bothJ','raw']]
    tests.extend([(a,b) for a in arms[:2] for b in ['raw','projection','joint','both']])
    tests.extend([('joint','raw'),('long','raw'),('projection','raw'),('joint','projection'),('bothJ','raw')])
    tests.extend(pairs)
    if sys.argv[1]=='counts':s.emit(events)
    else:s.report(data,list(s.p12)+modes+arms,tests,sys.argv[1],['confirmation'])
if __name__=='__main__':main()
