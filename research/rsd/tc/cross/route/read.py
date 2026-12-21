"""Verify unchanged modes and score four hash injections across the same images."""
from pathlib import Path
import sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from measure import configure,choices,unpack,s,archive,pack,tagged,prepare,correlate,groups
def anchor(path,g,p,m):
    configure(g)
    ref=dict(unpack(d.parent/'window'/(g+'.tar.xz'),s.programs,choices('window',g)))
    assert ref[p,m]==(Path(path)/(p+'_'+m+'.log')).read_bytes()
    print('anchor matched',p,m)

import tarfile,io,json
from probe.score import report
anchors={'old45':('edn','repeat'),'new9':('cobs','older'),'eight':('rectpack','repeat'),'long':('yxml','exit')}
def save(src,dest):
    with tarfile.open(dest/'anchors.tar.xz','x:xz',preset=2) as tar:
        for p,m in anchors.values():
            info=tarfile.TarInfo(p+'_'+m+'.log')
            data=(src/info.name).read_bytes()
            info.size=len(data)
            tar.addfile(info,io.BytesIO(data))
    for g in anchors:
        configure(g)
        arms=choices('route','modes')
        assert f'Finished {len(s.programs)*len(arms)} jobs and 0 failures' in (src/(g+'.log')).read_text()
        pack.archive(src/g,dest/(g+'.tar.xz'),arms)

def main(out):
    with tarfile.open(d/'anchors.tar.xz','r|xz') as tar:
        archived={i.name:tar.extractfile(i).read() for i in tar}
        assert len(archived)==len(tar.getnames())==4
    arms=json.loads((d/'modes.json').read_text())
    expected=['tag','row','two','placebo']
    assert arms=={k:['+loop_rule=1','+window='+str(i)] for i,k in enumerate(expected,3)}
    results=[];events=[];summary=[]
    for g,(p0,m0) in anchors.items():
        rows=prepare(g,'window')
        for (p,m),data in unpack(d.parent/'window'/(g+'.tar.xz'),s.programs,choices('window',g)):
            if (p,m)==(p0,m0):assert data==archived.pop(p+'_'+m+'.log')
            assert (p,m) not in rows
            clean,_=tagged(data,m,'window')
            rows[p,m]=correlate(rows[p,'native'][1],clean)
        for (p,m),data in unpack(d/(g+'.tar.xz'),s.programs,arms):
            mark=f'WINDOW {expected.index(m)+3}\n'.encode()
            assert data.count(mark)==data.count(b'WINDOW ')==1
            clean,evt=tagged(data.replace(mark,b'WINDOW 0\n'),'exit','window')
            assert (p,m) not in rows
            rows[p,m]=correlate(rows[p,'native'][1],clean)
            events.append(dict(group=g,program=p,mode=m,**evt))
        s.validate(rows)
        refs=['exit','repeat','older','both','raw','literalE','combined']
        for p in s.programs:
            for m in refs+expected:
                results.append(dict(group=g,program=p,mode=m,**rows[p,m][0]))
        pairs=[(m,b) for m in arms for b in refs+['placebo'] if m!=b]
        for row in s.score(rows,pairs,[g]):
            row['period_margin']=100/(1+row['cycles']/100)-100
            summary.append({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})
    assert len(events)==272 and not archived and len(results)==68*11
    for name,t in [('results',results),('events',events),('summary',summary)]:
        report(t,out,name+'.csv',d)
    print('4 exact replays and 272 core jobs,',len(summary),'remapping comparisons')
if __name__=='__main__':
    if sys.argv[1:2]==['anchor']:anchor(*sys.argv[2:])
    elif sys.argv[1:2]==['pack']:save(*map(Path,sys.argv[2:]))
    else:main(d if sys.argv[1:]==['--write'] else None)
