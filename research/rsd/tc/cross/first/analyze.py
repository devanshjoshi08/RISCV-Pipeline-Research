"""Compare first-only runs to both their controls. Reused controls are labeled."""
import sys, io, tarfile, csv, re
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from measure import prepare,tagged,s,groups,correlate,unpack
from probe.score import report

def pack(source,dest):
    names=sorted(f.name for f in source.glob('*.log'))
    with tarfile.open(dest,'x:xz',preset=2) as archive:
        for file in names:
            raw=(source/file).read_bytes()
            assert raw.count(b' done=1\n')==raw.count(b'OBS cycles=')==1
            f=tarfile.TarInfo(file)
            f.size=len(raw)
            archive.addfile(f,io.BytesIO(raw))

def main(out):
    marks={(r['program'],r['mode']):r for r in csv.DictReader((here.parent/'probe/first.csv').open())}
    jobs=[];obs=[];summaries=[]
    with tarfile.open(here/'first.tar.xz') as ar:
        logs={f.name:ar.extractfile(f).read() for f in ar}
        assert len(logs)==len(ar.getnames())==61
    for group in groups:
        rows=prepare(group,'guard')
        for (p,m),full in unpack(here.parent/'guard'/(group+'.tar.xz'),s.programs,['exit','literalE']):
            control=rows[p,m]
            whole,stats=tagged(full,m,'guard')
            rows[p,'guard_'+m]=correlate(rows[p,'native'][1],whole)
            mark=marks.pop((p,m),None)
            if not mark:
                assert stats['skipped']==0 and whole==control[1]
                rows[p,'first_'+m]=control
            else:
                assert stats['skipped']>0 and mark['group']==group
                for mask in ([0,1,2,3] if p=='rectpack' else [3]):
                    raw=logs.pop(p+'_'+m+'_'+str(mask)+'.log')
                    target,=re.findall(rb'^TARGET (.*)$',raw,re.M)
                    assert target.decode().split()==[mark[k] for k in ('cycle','bank','pc','history')]
                    stale=[list(map(int,s.split())) for s in re.findall(rb'^STALE (.*)$',raw,re.M)]
                    event=stale[0]
                    assert event[:4]==[int(mark[k]) for k in ('cycle','row','requested','present')]
                    assert [r[4] for r in stale]==[mask]+[0]*(len(stale)-1)
                    assert event[-1]==int(mark['actual']) and all(x[2]!=x[3] for x in stale)
                    residual=re.sub(rb'^(?:TARGET|STALE) .*\n',b'',raw,flags=re.M)
                    plain,counts=tagged(residual,m,'first')
                    score=correlate(rows[p,'native'][1],plain)
                    assert {pc:x[:2] for pc,x in score[2].items()}=={pc:x[:2] for pc,x in control[2].items()}
                    if not mask:assert plain==control[1]
                    if mask==3:
                        rows[p,'first_'+m]=score
                        if stats['skipped']==1:assert plain==whole
                    if p=='rectpack' and mask in (1,2):assert plain==(whole if mask==1 else control[1])
                    if p=='rectpack' and mask==3:assert plain==whole
                    jobs.append(dict(**mark,mask=mask,counter=event[5],useful=event[6],
                        useful_write=event[7],trained_correct=event[8],stale_count=len(stale),
                        cycles=score[0]['cycles'],errors=score[0]['errors'],delta_cycles=score[0]['cycles']-control[0]['cycles'],
                        delta_errors=score[0]['errors']-control[0]['errors'],equal_all=int(plain==whole)))
            for arm in [m,'first_'+m,'guard_'+m]:
                obs.append(dict(group=group,program=p,mode=arm,reused=int(not mark and arm.startswith('first_')),**rows[p,arm][0]))
        s.validate(rows)
        comparisons=[('first_exit','exit'),('first_literalE','literalE'),('literalE','exit'),
                     ('first_literalE','first_exit'),('guard_exit','first_exit'),('guard_literalE','first_literalE')]
        summaries.extend({k:round(v,7) if isinstance(v,float) else v for k,v in r.items()} for r in s.score(rows,comparisons,[group]))
    assert not logs and not marks
    for name,table in [('interventions',jobs),('results',obs),('summary',summaries)]:
        report(table,out,name+'.csv',here)
    print(len(jobs),'interventions checked,',len(obs),'rows including inherited controls')
if __name__=='__main__':
    if sys.argv[1:2]==['pack']:pack(Path(sys.argv[2]),Path(sys.argv[3]))
    else:main(here if sys.argv[1:]==['--write'] else None)
