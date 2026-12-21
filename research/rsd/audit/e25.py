"""Independently check E25 raw runs, loop activity, state and cycle comparisons."""
import argparse
import csv
import hashlib
import re
import shutil
import tarfile
import tempfile
from pathlib import Path
from statistics import geometric_mean

R=Path(__file__).resolve().parents[1]
SOURCES=[('workloads','e12/branch_reference.csv'),('holdout','e12/branch_holdout.csv'),
         ('extended','extended/branches.csv'),('unseen','unseen/branches.csv')]
TABLES={'cl':4,'xl':5,'ct':1}


def csvrows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def unique(path,key):
    rows=csvrows(path)
    result={key(r):r for r in rows}
    assert len(result)==len(rows),path
    return result


def entry(path,p,m,mode,r,b,archive):
    log=(path/'sim.log').read_text()
    assert 'Assertion failed' not in log and 'Simulation result: pc_goal' in log
    lines=set(log.splitlines())
    assert {f'E22 {mode} {TABLES[m]}','PROBE bits 10 reread 0','E12 1 0','JUMP 2','HYBRID 0',
            'SETTING -1 455 0','MDMODE 0 PRESET -1 -1 -1 -1','ERASED 0','TAGSTATS 1 0 0 0'}<=lines,path
    if archive:
        image,filename=(path/'code.sha256').read_text().split()
        assert filename=='code.hex'
    else:
        image=hashlib.sha256((path/'code.hex').read_bytes()).hexdigest()
    assert image==b['sha256']
    expected=[int(s,16) for s in r['x0_through_x31'].split()]
    actual=[int(s,16) for s in (path/'reg.out.hex').read_text().split()]
    assert actual==expected+[0x1004]+[0]*32
    assert expected[10]==0x600d0001 and int(r['corrupt_a0'],16)==0
    def extract(label,vector=False):
        pattern='^'+re.escape(label)+(r' +([0-9 ]+)$' if vector else r': +(\d+)$')
        matches=re.findall(pattern,log,re.M)
        assert len(matches)==1,(path,label)
        return list(map(int,matches[0].split())) if vector else int(matches[0])
    out=dict(program=p,model=m,mode=mode,sweep=0,cycles=extract('Elapsed cycles'),
             instructions=extract('Num of committed RISC-V-ops'),
             branch_recoveries=extract('Num of branch prediction misses'),
             decode_flushes=extract('Num of branch prediction misses detected on decode'),
             memory_recoveries=extract('Num of memory dependency prediction misses'),sha256=image)
    for label,keys in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),
                       ('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),
                       ('HYBRID_STATS','updates disagreements global_correct'),('MODEL_EVENTS','reads writes')]:
        out.update(zip(keys.split(),extract(label,True),strict=True))
    assert out['instructions']==int(r['instructions'])==int(b['instructions']),path
    assert out['conditional']==int(b['conditional']) and out['direction_miss']<=out['conditional']
    assert out['jumps_before_goal']==sum(int(b[k]) for k in ('jal_before_goal','jalr_before_goal'))
    assert out['accepted']==out['serviced']+out['pending'] and out['serviced']==out['writes']
    assert out['unmatched']==out['overflow']==out['updates']==0
    assert out['reads']==2*out['cycles'],path
    hits,different,changed,steps,resets=extract('SPEC_LOOP',True)
    assert 0<=changed<=different<=hits<=out['reads']
    assert steps<=out['reads'] and resets<=out['cycles']
    if m=='ct':
        assert hits==different==changed==steps==resets==0
    return out,dict(queries=hits,live_diff=different,changed_dir=changed,steps=steps,restores=resets)


def verify(root,group,archive):
    dev=group=='loopsDev'
    refs={}
    for source,count in (SOURCES[:3] if dev else SOURCES[3:]):
        r=unique(R/source/'reference.csv',lambda d:d['program'])
        b=unique(R/count,lambda d:d['program'])
        assert r.keys()==b.keys() and not (r.keys()&refs.keys())
        refs.update({p:(r[p],b[p]) for p in r})
    assert len(refs)==(18 if dev else 8)
    key=lambda d:(d['program'],d['model'],int(d['mode']))
    baseline=unique(R/'e23'/('stage23.csv' if dev else 'unseen23.csv'),key)
    jobs={(p,m,n) for p in refs for m in (['cl','xl'] if dev else TABLES) for n in (30,31)}
    dest=root/group
    results=unique(dest/'summary.csv',key)
    assert results.keys()==jobs
    assert {x.name for x in dest.iterdir() if x.is_dir()}=={f'{p}_{m}{n}' for p,m,n in jobs}
    rows=[]
    for k in sorted(jobs):
        p,m,n=k
        out,extra=entry(dest/f'{p}_{m}{n}',p,m,n,*refs[p],archive)
        assert {x:str(v) for x,v in out.items()}==results[k],k
        if m=='ct':
            assert results[k]==baseline[k],k
        rows.append(dict(cohort=group,program=p,model=m,mode=n,cycles=out['cycles'],
                         misses=out['direction_miss'],memory=out['memory_recoveries'],**extra))
    if dev:
        for p in refs:
            for n in (30,31):
                row=baseline[p,'ct',n]
                assert row['sha256']==refs[p][1]['sha256']
                results[p,'ct',n]=row
    print(group,'verified runs',len(rows),'controls',('E23 archive' if dev else 'all 16 ct repeats matched E23'))
    for m in ('cl','xl'):
        for n in (30,31):
            subset=[r for r in rows if r['model']==m and r['mode']==n]
            print(m,n,'programs with live vs serviced differences',sum(r['changed_dir']!=0 for r in subset),
                  'sum',sum(r['changed_dir'] for r in subset),'restores',sum(r['restores'] for r in subset))
    for test,ctrl in [('cl31','cl30'),('xl31','xl30'),('ct31','ct30'),('ct31','cl30'),
                      ('ct31','xl30'),('ct31','cl31'),('ct31','xl31')]:
        pairs={p:(results[p,test[:2],int(test[2:])],results[p,ctrl[:2],int(ctrl[2:])]) for p in refs}
        ratios={p:int(a['cycles'])/int(b['cycles']) for p,(a,b) in pairs.items()}
        wins,ties,losses=([p for p,v in ratios.items() if f(v)] for f in
                         (lambda v:v<1,lambda v:v==1,lambda v:v>1))
        omit=[geometric_mean(v for k,v in ratios.items() if k!=p) for p in ratios]
        def delta(key):
            return sum(int(a[key])-int(b[key]) for a,b in pairs.values())
        print(test,ctrl,f'cycles {geometric_mean(ratios.values())-1:+.4%}',len(wins),len(ties),len(losses),
              f'leave-one-out [{min(omit)-1:+.4%},{max(omit)-1:+.4%}]',
              'miss delta',delta('direction_miss'),'memory changed',
              sum(a['memory_recoveries']!=b['memory_recoveries'] for a,b in pairs.values()),
              'worst',max(ratios,key=ratios.get),f'{max(ratios.values())-1:+.4%}')
    return rows


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,nargs='?',help='Raw run parent. Omit to check the archived logs and digests.')
    parser.add_argument('--dev-only',action='store_true')
    parser.add_argument('--csv',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='rsd-synthesis-e25-') as tmp:
        root=args.root or Path(tmp)
        if args.root is None:
            with tarfile.open(R/'e25/records.tar.xz','r|xz') as a:
                seen=set()
                for item in a:
                    assert item.isfile() and item.name not in seen
                    assert re.fullmatch(r'loops(Dev|New)/[a-z0-9_-]+/(sim.log|reg.out.hex|serial.out.txt|code.sha256)',item.name)
                    seen.add(item.name)
                    dest=root/item.name
                    dest.parent.mkdir(exist_ok=True,parents=True)
                    dest.write_bytes(a.extractfile(item).read())
                assert len(seen)==480
            for group in ('loopsDev','loopsNew'):
                shutil.copyfile(R/'e25'/(group+'.csv'),root/group/'summary.csv')
        rows=verify(root,'loopsDev',args.root is None)
        if not args.dev_only:
            rows+=verify(root,'loopsNew',args.root is None)
    if args.csv:
        with args.csv.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
