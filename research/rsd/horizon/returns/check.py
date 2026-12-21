"""Offline audit by default. Pass five corpus directories to redo the raw replay."""
import csv, io, struct, sys, tempfile
from pathlib import Path
from collections import Counter, defaultdict
from extract import here,jobs,rows,extract
if not __debug__: raise RuntimeError('checks required')
controls=['d8','d16','d32','inf','ring','ret','call','both']
def step(s, call, item, limit, cut_call, cut_ret):
    # item[0] is a full slot (x86) or expected return PC (CBP).
    k=item[0]
    cut=0
    if k and ((call and cut_call) or (not call and cut_ret and s and k!=s[-1][0])):
        pos=[i for i,e in enumerate(s) if e[0]==k]
        if len(pos)==1:
            cut=len(s)-pos[0]
            del s[pos[0]:]
    if call:
        if limit and len(s)==limit:del s[0]
        s.append(item)
    elif not cut and s:s.pop()
    return cut

def unit():
    s=[(10,1),(20,2),(30,3)]
    assert step(s,1,(20,4),16,True,True)==2 and s==[(10,1),(20,4)]
    assert step(s,0,(10,5),16,True,True)==2 and not s
    s=[(10,1),(10,2),(30,3)]
    assert step(s,0,(10,4),16,False,True)==0 and len(s)==2
    assert step(s,1,(20,1),2,False,False)==0 and s==[(10,2),(20,1)]

def replay(folder,label,name):
    cbp=label.startswith('cbp')
    warm,n=(400000,2400000) if cbp else (500000,3000000)
    raw=(folder/(label+'_'+name)).read_bytes()
    modes=controls[:6] if cbp else controls
    stacks={m:[] for m in modes}
    stats={m:Counter() for m in modes}
    ring=[None]*16
    head=0
    prev=0
    totals=Counter()
    for serial,pc,key,dest in struct.iter_unpack('<4Q',memoryview(raw)[4:]):
        i,call=divmod(serial,2)
        assert prev<i<=n
        prev=i
        use=i>warm
        if not call:totals['all_returns']+=1
        if use:
            totals['calls' if call else 'returns']+=1
            totals['no_slot']+=not key
            totals['excluded']+=not call and (not key or not dest)
        item=(key,pc)
        correct={}
        for m in modes:
            t=stats[m]
            s=stacks[m]
            if m=='ring':
                if call:
                    ring[head]=item
                    head=(head+1)%16
                    continue
                head=(head-1)%16
                pred=ring[head]
            else:
                pred=s[-1] if s else None
                cut=step(s,call,item,{'d8':8,'d32':32,'inf':None}.get(m,16),
                         m in ('call','both'),m in ('ret','both'))
                if use and cut:
                    t['cuts_on_call' if call else 'cuts_on_return']+=1
                    t['extra_removed']+=cut if call else cut-1
            if call or not use or not key or not dest:continue
            hit=bool(pred and pred[0]==key)
            plausible=hit if cbp else bool(pred and 1<=dest-pred[1]<=15)
            correct[m]=(hit,plausible)
            t['empty']+=pred is None
            t['miss']+=not hit
            t['bad_target']+=not plausible
            t['match_bad_target']+=hit and not plausible
        if correct:
            assert len(correct)==len(modes)
            for m,(hit,plausible) in correct.items():
                ref=correct['ret' if m=='both' else 'd16']
                t=stats[m]
                t['fix']+=hit and not ref[0]
                t['harm']+=not hit and ref[0]
                t['fix_target']+=plausible and not ref[1]
                t['harm_target']+=not plausible and ref[1]
    for m in modes:
        yield dict(source=label,region=name,mode=m,measured=n-warm,
                   anomaly=int.from_bytes(raw[:4],'little'),
                   **{k:totals[k] for k in 'all_returns calls returns no_slot excluded'.split()},
                   **{k:stats[m][k] for k in 'cuts_on_call cuts_on_return extra_removed empty miss bad_target match_bad_target fix harm fix_target harm_target'.split()})

def report(path,table,write):
    output=io.StringIO()
    w=csv.DictWriter(output,fieldnames=table[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(table)
    if write:
        with (here/path).open('x') as f:f.write(output.getvalue())
    else:assert (here/path).read_text()==output.getvalue(),path

def audit(data,write):
    # Cross-check every CBP return count, including warmup, against the earlier study.
    cbp_refs={('cbp1' if r['group']=='early' else 'cbp2',r['program']):int(r['all_returns'])
              for r in rows(here.parent/'targets/programs.csv') if r['group'] in ('early','late') and r['delay']=='0'}
    assert len(cbp_refs)==12
    index=[(label,name,m) for label,name,*_ in jobs() for m in (controls[:6] if label.startswith('cbp') else controls)]
    assert [(r['source'],r['region'],r['mode']) for r in data]==index
    assert len(index)==len(set(index))==12*6+95*8
    table={(r['source'],r['region'],r['mode']):r for r in data}
    totals=defaultdict(Counter)
    program=defaultdict(Counter)
    for r in data:
        label,name,m=r['source'],r['region'],r['mode']
        cbp=label.startswith('cbp')
        if cbp: assert cbp_refs[label,name]==r['all_returns'] and r['miss']==r['bad_target']
        assert r['measured']==(2000000 if cbp else 2500000)
        assert 0<=r['empty']<=r['miss']<=r['returns']-r['excluded']<=r['all_returns']
        assert r['empty']<=r['bad_target']<=r['returns']-r['excluded']
        assert 0<=r['match_bad_target']<=r['bad_target']
        ref=table[label,name,'ret' if m=='both' else 'd16']
        assert r['fix']-r['harm']==ref['miss']-r['miss']
        assert r['fix_target']-r['harm_target']==ref['bad_target']-r['bad_target']
        for k in 'measured anomaly all_returns calls returns no_slot excluded'.split():assert ref[k]==r[k]
        if m not in ('ret','both'):assert not r['cuts_on_return']
        if m not in ('call','both'):assert not r['cuts_on_call']
        counts=Counter({k:v for k,v in r.items() if isinstance(v,int)})
        counts['regions']=1
        totals['cbp' if cbp else 'x86',m].update(counts)
        if m=='both':program[name.split('-')[0]].update(counts)
    assert len(program)==20
    report('summary.csv',[dict(corpus=c,mode=m,**t) for (c,m),t in totals.items()],write)
    detail=[]
    pooled=totals['x86','both']
    for name,t in sorted(program.items()):
        gain=t['fix']-t['harm']
        target=t['fix_target']-t['harm_target']
        detail.append(dict(program=name,regions=t['regions'],positions=t['measured'],gain=gain,
                            per_k=round(1000*gain/t['measured'],7),target_gain=target,
                            omit_gain=pooled['fix']-pooled['harm']-gain,
                            passes=int(gain*20000>=t['measured'] and target>0)))
    report('programs.csv',detail,write)
    print('Passing x86 programs',[r['program'] for r in detail if r['passes']])
    print('Minimum pooled omit-one gain',min(r['omit_gain'] for r in detail))
    print('Decision','advance' if sum(r['passes'] for r in detail)>=3 and min(r['omit_gain'] for r in detail)>0 else 'stop')

def consistency(folder):
    # Post hoc diagnostic using unbounded LIFO pairing independently of step().
    for label,name,*_ in jobs():
        blob=(folder/(label+'_'+name)).read_bytes()
        events=(len(blob)-4)//32
        cbp=label.startswith('cbp')
        assert int.from_bytes(blob[:4],'little')==(0 if cbp else events)
        if cbp:continue
        lengths=defaultdict(set)
        s=[]
        wrong=reused=count=0
        for serial,pc,key,dest in struct.iter_unpack('<4Q',memoryview(blob)[4:]):
            i,call=divmod(serial,2)
            assert key
            if call:
                reused+=any(key==k for k,_ in s)
                s.append((key,pc))
            elif s:
                k,p=s.pop()
                wrong+=k!=key
                if dest and i>500000:
                    count+=1
                    lengths[p].add(dest-p)
        offsets=[d for ds in lengths.values() for d in ds]
        yield dict(source=label,region=name,events=events,wrong=wrong,reused=reused,
                   measured_pairs=count,sites=len(lengths),ambiguous=sum(len(v)>1 for v in lengths.values()),
                   shortest=min(offsets,default=0),longest=max(offsets,default=0))

def check_consistency(table):
    sub=[r for r in rows(here/'regions.csv') if r['mode']=='inf' and not r['source'].startswith('cbp')]
    assert len(table)==len(sub)==95
    for v,r in zip(table,sub):
        assert (v['source'],v['region'])==(r['source'],r['region'])
        assert int(v['events'])==int(r['anomaly'])
        assert int(v['measured_pairs'])==int(r['returns'])-int(r['excluded'])-int(r['empty'])
        assert not any(int(v[k]) for k in ('wrong','reused','ambiguous'))
    print('x86 region-site pairs',sum(int(v['sites']) for v in table))

def run(folder,write):
    data=[r for label,name,*_ in jobs() for r in replay(folder,label,name)]
    report('regions.csv',data,write)
    audit(data,write)
    cross=list(consistency(folder))
    check_consistency(cross)
    report('consistency.csv',cross,write)
if __name__=='__main__':
    unit()
    args=sys.argv[1:]
    write=args[:1]==['--write']
    if write:args=args[1:]
    if not args:
        assert not write
        audit([{k:v if k in ['source','region','mode'] else int(v) for k,v in r.items()} for r in rows(here/'regions.csv')],False)
        check_consistency(rows(here/'consistency.csv'))
    elif args[0]=='--cache':
        run(Path(args[1]),write)
    else:
        with tempfile.TemporaryDirectory() as path:
            extract(list(map(Path,args)),Path(path))
            run(Path(path),write)
