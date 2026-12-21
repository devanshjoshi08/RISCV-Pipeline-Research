"""Recheck instrumented GSM replays, native writes, and dynamic instruction pairs."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
import re
from itertools import groupby
import sys

HERE = Path(__file__).resolve().parent
ADMISSION = HERE.parents[1]
sys.path.insert(0, str(ADMISSION.parent/'transfer/rtl'))
from verify_rtl import verify, records, references

JOBS = verify.jobs(['gsm_dec'], ['ct38', 'cl30', 'ct30', 'cl38'])
ARCHIVE = HERE/'trigger.tar.xz'


def table(name, data, save):
    path=HERE/(name+'.csv')
    if save:
        with path.open('x',newline='') as f:
            w=csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(data)
    for r, expected in zip(verify.read_csv(path), data, strict=True):
        verify.same(r, {k: str(v) for k,v in expected.items()}, name)


def baseline(refs):
    grid = [m+s for s in ('30','38') for m in ('ct','cl','lp')]
    rows = {}
    with verify.archive(ADMISSION/'train_0_transfer.tar.xz') as get:
        for key in verify.jobs(refs, grid):
            raw = get(key)
            if key in JOBS:
                # The reference executable logs inactive admission counters.
                raw[-1], count = re.subn(rb'^EXIT_TRAIN 0 [0-9]+ 0 0 0\n',b'',raw[-1],flags=re.M)
                assert count==1
                rows[key] = verify.parse(key,raw,refs,False)
    assert set(rows) == set(JOBS)
    return rows


def events(log):
    out=defaultdict(list)
    for line in log.decode().splitlines():
        if line.startswith('TR_'):
            kind,*items=line.split()
            row={k:int(v) for k,v in (pair.split('=') for pair in items)}
            assert len(row)==len(items)
            if kind!='TR_TRAIN':
                assert 536350<=row['count']<=536750
            out[kind[3:]].append(row)
    return out


def verify_writes(log, ev):
    native=[tuple(map(int,m)) for m in re.findall(rb'^APPLIED (\d+) (\d+) (\d+) 0$',log,re.M)]
    requested=[tuple(map(int,m)) for m in re.findall(rb'^REQUEST (\d+) (\d+) (\d+)$',log,re.M)]
    assert native==requested and len(native)==len(ev['TRAIN'])<40
    for (tick,committed,index), train in zip(native,ev['TRAIN'],strict=True):
        assert train['cycle']+1==tick and committed>=train['count']
        assert index==train['idx']==(train['load']>>2)&1023
        assert train['valid'] and train['regok'] and train['update'] and not train['flush']
        train['applied_cycle']=tick
        train['applied_count']=committed
    return native


def observe(job,ev):
    st,=[r for r in ev['STORE'] if r['pc']==0x1ba8 and r['va']==0x8001fcee]
    loads=[r for r in ev['LOAD'] if r['pc']==0x2038 and r['va']==st['va']]
    ld,final=loads[0],loads[-1]
    for x in [st,*loads]:
        assert x['pa']==0x02fcee and x['size']==1
        assert x['valid']==x['regok']==x['update']==1 and x['flush']==0
    cm={}
    for n,group in groupby(ev['COMMIT'],key=lambda r:r['count']):
        batch=list(group)
        assert len(batch) in (1,2)
        for k,r in enumerate(batch,n-len(batch)+1):
            cm[k]=r
    assert list(cm)==list(range(min(cm),max(cm)+1))
    def identity(x): return x['pc'],x['sid']
    start,end=536518,536554
    for k,x in [(start,st),(end,final)]:
        assert identity(cm[k])==identity(x)
    def locate(x):
        i,=[i for i,r in enumerate(ev['RENAME']) if identity(x)==identity(r)]
        assert ev['RENAME'][i]['al']==x['al']
        return i
    renamed=ev['RENAME'][locate(st):locate(ld)+1]
    path=tuple(cm[k]['pc'] for k in range(start,end+1))
    assert renamed[2]['pc']==0x1bb0
    b,=[r for r in ev['BRANCH'] if identity(r)==identity(renamed[2])]
    assert b['actual']==0 and b['pred']==b['mispred']==int(job.endswith('ct30'))
    retained=renamed
    if b['mispred']:
        rec,=[r for r in ev['REC'] if r['cycle']==b['cycle']+1]
        assert (rec['head'],rec['tail'],rec['all'])==(8,14,0)
        assert [r['al'] for r in renamed[3:9]]==list(range(8,14))
        retained=renamed[:3]+renamed[9:]
    assert [r['al'] for r in retained]==list(range(5,42))
    assert tuple(r['pc'] for r in retained)==path
    ts=[r for r in ev['TRAIN'] if r['idx']==14]
    delta=ld['cycle']-st['cycle']
    assert len(ts)==int(delta<=0)==int(job.endswith(('ct38','cl30')))
    assert len(loads)==1+len(ts)
    source='none'
    applied=flush=tail=''
    if ts:
        t,=ts
        for key in ('cycle','sid','al','va','pa','head','tail'):
            assert st[key]==t[key]
        assert t['store']==st['pc'] and t['load']==ld['pc']
        assert t['first']==st['lq']==t['head']==8 and ld['lq']==9 and t['tail']==11
        assert t['execute']==1 and not t['replace'] and t['applied_count']==536517
        applied=t['applied_cycle']
        parallel=[r for r in ev['LOAD'] if r['cycle']==st['cycle']]
        if t['picked']:
            assert not parallel
            assert t['ptr']==ld['lq'] and t['pc']==ld['pc'] and t['block']==ld['pa']>>2
            assert t['match']==t['finished']==t['srcok']==1 and delta<0
            source='queued'
        else:
            assert delta==0 and parallel==[ld]
            source='same_cycle'
        rec=next(r for r in ev['REC'] if r['cycle']>st['cycle'])
        flush,tail=rec['cycle'],rec['tail']
        assert applied<flush==st['cycle']+3 and not rec['all']
        assert st['al']<rec['head']==6<=ld['al']<tail
        assert flush<ev['RENAME'][locate(final)]['cycle']<=final['cycle']
        assert not any(identity(r)==identity(ld) for r in cm.values())
    return dict(job=job,source=source,store_pc=st['pc'],load_pc=ld['pc'],va=st['va'],pa=st['pa'],
                store_cycle=st['cycle'],load_cycle=ld['cycle'],load_minus_store=delta,
                store_sid=st['sid'],load_sid=ld['sid'],applied_cycle=applied,flush_cycle=flush,
                flush_tail=tail,final_load_sid=final['sid'],final_load_cycle=final['cycle'],
                store_commit=cm[start]['cycle'],load_commit=cm[end]['cycle'],store_ordinal=start,
                load_ordinal=end,rename_length=len(renamed),retired_length=len(path),
                branch_cycle=b['cycle'],branch_mispred=b['mispred']),path


def main():
    if not __debug__: raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--replay',type=Path,help='Compare new jobs with the archived diagnostics')
    mode.add_argument('--record',type=Path,help='Fresh instrumented RSD output directory')
    ap.add_argument('--reference',type=Path,help='Original train_0_transfer summary.csv')
    args=ap.parse_args()
    refs,_=references()
    old=baseline(refs)
    if args.reference:
        originals={verify.key(r):r for r in verify.read_csv(args.reference)}
        for k in JOBS: verify.same(originals[k],old[k][0],k)
    if args.record or args.replay:
        claims=verify.read_csv((args.record or args.replay)/'summary.csv')
        assert list(map(verify.key,claims))==JOBS
        for k,r in zip(JOBS,claims,strict=True): verify.same(old[k][0],r,k)
    if args.record:
        assert args.reference
        records.make(ARCHIVE,dict(zip(JOBS,claims,strict=True)),args.record)
    rows, training, detail=[],[],[]
    paths=set()
    with verify.archive(ARCHIVE) as get:
        for job in JOBS:
            files=get(job)
            log=files[-1]
            ev=events(log)
            if args.replay:
                fresh=[(records.digest(args.replay/job/'code.hex')+'  code.hex\n').encode()]
                fresh.extend((args.replay/job/name).read_bytes() for name in verify.FILES[1:])
                assert events(fresh[-1])==ev
                fresh[-1]=re.sub(rb'^TR_[A-Z]+ .*\n',b'',fresh[-1],flags=re.M)
                assert verify.parse(job,fresh,refs,False)==old[job]
            native=verify_writes(log,ev)
            files[-1]=re.sub(rb'^TR_[A-Z]+ .*\n',b'',log,flags=re.M)
            row,digest,_=verify.parse(job,files,refs,False)
            verify.same(row,old[job][0],job)
            assert digest==old[job][1],job
            obs,path=observe(job,ev)
            detail.append(obs)
            paths.add(path)
            rows.append(row)
            training.extend(dict(job=job,**r) for r in ev['TRAIN'])
            print(job,'cycles',row['cycles'],'direction',row['direction_miss'],'writes',len(native))
    assert len(paths)==1
    table('observations',detail,args.record)
    table('summary',rows,args.record)
    table('training',training,args.record)


if __name__=='__main__': main()
