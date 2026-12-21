"""Restore original rows from per-job RSD logs, checking each memory intervention."""
from pathlib import Path
import sys,re,csv
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import audit as saved
from audit import verify,records
assert __debug__
saved.extend()
treat={'suppress':(0,14,0),'inject':(536517,14,0),'placebo':(0,15,0),'sweep':(-1,455,1)}
def grid(series):
    if series in ('gsm','loopgsm'):
        for name in treat:
            yield series+'_'+name,verify.jobs(['gsm_dec'],['ct30','ct38'] if series=='gsm' else ['cl30','cl38','lp30','lp38']),name
    elif series=='rotate':
        for group in ('transfer','new','dev','eight'):
            arms=['ct30','ct38','cl30','cl38'] if group in ('transfer','new') else ['ct38','cl38']
            yield 'rotate_'+group,verify.jobs(saved.sets[group],arms),'sweep'
    else:raise ValueError(series)
def main(series,source):
    for name,jobs,key in grid(series):
        dest=here/(name+'.tar.xz')
        if source:
            orig=source/name
            rows=verify.read_csv(orig/'summary.csv')
            assert list(map(verify.key,rows))==jobs and len(jobs)==len(list(orig.glob('*/sim.log')))
            if not dest.exists():records.make(dest,{verify.key(r):r for r in rows},orig)
        with verify.archive(dest) as fetch:
            for ix,job in enumerate(jobs):
                files=fetch(job)
                setting,focus,sweep=treat[key]
                log=files[-1]
                setup=f'SETTING {setting} {focus} {sweep}'.encode()
                assert re.findall(b'^SETTING .*$',log,re.M)==[setup]
                def pattern(label,n):
                    return [tuple(map(int,z.split())) for z in re.findall(label+rb' ((?:\d+ ){%d}\d+)$'%(n-1),log,re.M)]
                requests=pattern(b'^REQUEST',3)
                applied=pattern(b'^APPLIED',4)
                [(erased,)]=pattern(b'^ERASED',1)
                assert (erased>0)==bool(sweep)
                assert all(0<=q[2]<1024 for q in requests+applied)
                assert len(requests)<=40 and len(applied)<=41
                natural=[a[:3] for a in applied if a[-1]==0]
                assert natural==[a for a in requests if setting<0 or a[2]!=focus]
                injected=[q for q in applied if q[-1]!=0]
                if key=='inject':
                    assert len(injected)==1 and injected[0][1:]==(536517,14,1)
                else:assert not injected
                if not sweep:
                    assert len(requests)<40
                    assert all(0<q[0] and 0<=q[1]<=1146004 for q in requests+applied)
                    if key=='placebo':assert all(q[2]!=15 for q in requests)
                # Remove the two verified intervention-specific headers before the common checks.
                files[-1]=log.replace(setup,b'SETTING -1 455 0').replace(f'ERASED {erased}'.encode(),b'ERASED 0')
                row,_,_=verify.parse(job,files,saved.refs,False)
                row['sweep']=str(sweep)
                if source: verify.same(row,rows[ix],job)
                def first(label):
                    [s]=re.findall(rb'^Num of '+re.escape(label)+rb' misses:\s*(\d+)$',log,re.M)
                    return int(s)
                when=[a for a in applied if a[2]==14]
                yield dict(**row,treatment=key,force_at=setting,focus=focus,erased=erased,
                     requests_logged=len(requests),censored=int(len(requests)==40),applied14_logged=len(when),
                     first14_cycle=when[0][0] if when else '',first14_commits=when[0][1] if when else '',
                     instruction_cache=first(b'I$'),data_load=first(b'D$ load'),data_store=first(b'D$ store'))
if __name__=='__main__':
    rows=list(main(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None))
    writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
