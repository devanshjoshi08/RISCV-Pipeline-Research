"""Check E27 raw logs against independent architecture references and report cycle changes."""
import argparse
import csv
import re
import shutil
import tarfile
import tempfile
from pathlib import Path
from statistics import geometric_mean
from e25 import SOURCES, R, unique, entry

def verify(root,group,archive):
    dev=group=='guardDev'
    refs={}
    for source,count in (SOURCES[:3] if dev else SOURCES[3:]):
        r=unique(R/source/'reference.csv',lambda d:d['program'])
        b=unique(R/count,lambda d:d['program'])
        assert r.keys()==b.keys() and not (r.keys()&refs.keys())
        refs.update({p:(r[p],b[p]) for p in r})
    assert len(refs)==(18 if dev else 8)
    key=lambda d:(d['program'],d['model'],int(d['mode']))
    ct=unique(R/'e23'/('stage23.csv' if dev else 'unseen23.csv'),key)
    cl=unique(R/'e25'/('loopsDev.csv' if dev else 'loopsNew.csv'),key)
    grid=('ct30','ct31','ct35','ct36','ct37','cl30','cl31')
    jobs={(p,m[:2],int(m[2:])) for p in refs for m in grid}
    dest=root/group
    results=unique(dest/'summary.csv',key)
    assert results.keys()==jobs
    assert {x.name for x in dest.iterdir() if x.is_dir()}=={f'{p}_{m}{n}' for p,m,n in jobs}
    rows=[]
    for k in sorted(jobs):
        p,m,n=k
        job=dest/f'{p}_{m}{n}'
        out,extra=entry(job,p,m,n,*refs[p],archive)
        assert {x:str(v) for x,v in out.items()}==results[k],k
        log=(job/'sim.log').read_text()
        suppress,=re.findall(r'^SUPPRESSED (\d+)$',log,re.M)
        events,=re.findall(r'^UPDATES (\d+) DIFF (\d+) CROSS (\d+) QUEUED (\d+)$',log,re.M)
        writes,diff,cross,queued=map(int,events)
        assert writes==out['writes'] and 0<=cross<=diff<=writes and queued==out['queued']
        assert out['writes']<=out['cycles'] and out['peak']<=32 and int(suppress)<=out['cycles']
        old=(ct if m=='ct' else cl).get(k)
        if old:
            assert old['sha256']==out['sha256']
            if m=='ct' and not int(suppress):
                assert results[k]==old,k
        rows.append(dict(cohort=group,program=p,model=m,mode=n,cycles=out['cycles'],
                         misses=out['direction_miss'],memory=out['memory_recoveries'],suppressed=int(suppress),
                         prior_cycles=int(old['cycles']) if old else '',prior_same=int(old==results[k]) if old else '',**extra))
    print(group,'verified runs',len(rows))
    print('programs with suppressed slots',sorted({r['program'] for r in rows if r['suppressed']}))
    for model in grid:
        block=[r for r in rows if r['model']+str(r['mode'])==model]
        print(model,'suppressed',sum(r['suppressed'] for r in block),
              'changed against prior controls',sum(r['prior_same']==0 for r in block) if model[2:] in ('30','31') else 'n/a',
              'peak',max(int(results[r['program'],r['model'],r['mode']]['peak']) for r in block))
    for test,ctrl in [('ct31',c) for c in grid if c!='ct31']+[('cl31','cl30'),('ct35','ct30'),('ct36','ct30'),('ct37','ct30')]:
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
    parser.add_argument('--new-only',action='store_true')
    parser.add_argument('--csv',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='rsd-audit-e27-') as tmp:
        root=args.root or Path(tmp)
        if args.root is None:
            with tarfile.open(R/'e27/records.tar.xz','r|xz') as a:
                seen=set()
                for item in a:
                    assert item.isfile() and item.name not in seen
                    assert re.fullmatch(r'guard(Dev|New)/[a-z0-9_-]+/(sim.log|reg.out.hex|serial.out.txt|code.sha256)',item.name)
                    seen.add(item.name)
                    dest=root/item.name
                    dest.parent.mkdir(exist_ok=True,parents=True)
                    dest.write_bytes(a.extractfile(item).read())
                assert len(seen)==728
            for group in ('guardDev','guardNew'):
                shutil.copyfile(R/'e27'/(group+'.csv'),root/group/'summary.csv')
        rows=[] if args.new_only else verify(root,'guardDev',args.root is None)
        rows+=verify(root,'guardNew',args.root is None)
    if args.csv:
        with args.csv.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
