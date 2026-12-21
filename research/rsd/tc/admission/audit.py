"""Verify and optionally archive executable and stale-build replays."""
import csv,re,sys
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'in_core'))
from verify_core import verify,records,refs,sets
assert __debug__
def extend():
    sets['transfer']=[]
    path=base.parent/'transfer'
    ref={r['program']:r for r in verify.read_csv(path/'reference.csv')}
    for b in verify.read_csv(path/'branches.csv'):
        p=b['program']
        r=ref.pop(p)
        assert p not in refs and len(r['x0_through_x31'].split())==32
        regs=[int(x,16) for x in r['x0_through_x31'].split()]
        assert regs[10]==0x600d0001 and int(r['corrupt_a0'],16)==0
        assert r['instructions']==b['instructions']
        assert all(q['sha256']!=b['sha256'] for _,q in refs.values())
        refs[p]=(regs+[0x1004]+[0]*32,b)
        sets['transfer'].append(p)
    assert sets['transfer'] and not ref
def run(series,source=None):
    transfer=series.startswith('transfer')
    fallback=series.endswith('back')
    if transfer: extend()
    old={}
    for g in ['dev','eight','new','extra_dev','extra_eight','extra_new','patterns']:
        d=base.parent/('in_core' if g=='patterns' else 'run')
        for r in verify.read_csv(d/(g+'.csv')):
            old[verify.key(r)]=r
    groups=[(0,'patterns')]+[(m,g) for m in [30,38] for g in ('patterns','dev','eight','new')]
    prefix='admit' if series=='stale' else 'train'
    if transfer:groups=[(m,'transfer') for m in [0,30,38]]
    if fallback:
        prefix='fallback'
        groups=[(m,g) for m,g in groups if m]
    # One distinct archive per executable and setting, including failed build attempts.
    result=[]
    for m,g in groups:
        name=f'{prefix}_{m}_{g}'
        path=base/(name+'.tar.xz')
        if source:
            src=source/name
            rows=verify.read_csv(src/'summary.csv')
            tasks={verify.key(r):r for r in rows}
            assert len(rows)==len(tasks)==len(list(src.glob('*/sim.log')))
            if not path.exists():records.make(path,tasks,src)
        grid=[model+str(i) for i in ([m] if m else [30,38]) for model in (['ct'] if g=='patterns' else ['ct','cl','lp'])]
        expected=verify.jobs(sets[g],grid)
        with verify.archive(path) as fetch:
            for ix,job in enumerate(expected):
                files=fetch(job)
                row,_,_=verify.parse(job,files,refs,False)
                if source:
                    verify.same(rows[ix],row,job)
                    # Compare all mode/counter fields, including those absent from the launcher's summaries.
                    pattern=rb'^EXIT_(?:FALLBACK|TRAIN) .*$'
                    assert re.findall(pattern,files[-1],re.M)==re.findall(pattern,(src/job/'sim.log').read_bytes(),re.M)
                kind=b'EXIT_FALLBACK' if fallback else b'EXIT_TRAIN'
                found=re.findall(rb'^'+kind+rb' (\d+) (\d+) (\d+) (\d+) (\d+)$',files[-1],re.M)
                if series=='stale':
                    assert not found
                    policy='stale'
                    events=ex=skips=alt=''
                else:
                    assert len(found)==1
                    rule,events,ex,skips,alt=map(int,found[0])
                    assert rule==m and (m==0 or str(m)==row['mode'])
                    assert skips+alt<=ex<=events==int(row['writes'])
                    if m==0:assert ex==0
                    policy='back' if fallback else ('exit' if m else 'ordinary')
                if not transfer and policy in ('ordinary','stale'):verify.same(row,old[job],job)
                result.append(dict(cohort=g,policy=policy,**row,events=events,exceptions=ex,direct=skips,protected_alt=alt))
    return result
if __name__=='__main__':
    assert sys.argv[1] in ('stale','development','transfer','back','transfer_back')
    data=run(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None)
    writer=csv.DictWriter(sys.stdout,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(data)
