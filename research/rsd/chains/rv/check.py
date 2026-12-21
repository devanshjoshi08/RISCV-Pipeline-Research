"""Recalculate all screens from per-miss deltas and independent retirement evidence."""
import csv,lzma,json,tarfile,sys,re,io
from collections import Counter,defaultdict
from pathlib import Path
assert __debug__
d=Path(__file__).resolve().parent
rv=d.parents[1]/'horizon'
write=sys.argv[1:]==['--write']
raw=json.load(lzma.open(d/'evidence.json.xz','rt'))
apps={r['program']:r for r in csv.DictReader((rv/'load/programs.csv').open()) if r['mode']=='full'}
with tarfile.open(rv/'load/captures.tar.xz') as tar:logs={f.name[:-4]:tar.extractfile(f).read() for f in tar}
direct=defaultdict(dict)
with lzma.open(rv/'bypass/events.csv.xz','rt') as f:
    for r in csv.DictReader(f):
        direct[r['program']][int(r['n'])]=(int(r['pc']),int(r['rn']),int(r['ex']),max(int(r['wb']),int(r['other']),int(r['rn'])))
assert len(apps)==len(raw)==len(logs)==68
fields='instructions conditional errors direct32 all_attempt all_matched all_late all_repeat_nonload all_residual all_to_wb late ld32 direct_load ready_rn both_ready latest_eq_ex residual_le1 residual_ge3 late_ticks operand_ticks residual_ticks floor_ticks arithmetic repeat repeat_arithmetic frontier_ready frontier_load last_load stale_version ex_only primary primary_visible primary_multiple loose earlier no_repeat_need late6 primary6 late12 primary12'.split()
extra='one_load load_address_by_rn base_by_rn load_wb_after_rn address_after_rn service_ticks base_after_rn load_service_ge4 observed branch_launch load_launch ideal_value'.split()
rows=[]
for p,meta in apps.items():
    sha,counts,ev=raw.pop(p)
    assert len(sha)==64 and len(counts)==10
    n,cond,err,dct,attempt,matched,late,recognized,all_res,all_wb=counts
    assert [n,cond,err,dct]==[int(meta[k]) for k in ('instructions','conditional','errors','eligible')]
    assert 0<=recognized<=matched<=attempt<=cond and 0<=late<=cond
    c=Counter(dict(zip(fields[:10],[n,cond,err,dct,attempt,matched,late,recognized,all_res,all_wb])))
    misses=re.findall(rb'^MISS (\d+) (\d+) (\d+)$',logs.pop(p),re.M)
    assert len(misses)==err==len(ev.splitlines())
    for m,s in zip(misses,ev.splitlines()):
        ordinal,pc,ret=map(int,m)
        (dt,tail,w,ld,d32,both,floor,nodes,leaves,depth,last,lload,hidden,learned,rep,fresh,
         done,offset,ahead,lateN,lateL,loff,base,ag,moved,early,instant)=map(int,s.split(','))
        rn=ret-tail-dt;ex=ret-tail
        assert rn>0 and tail>=1 and 0<=w<=dt and max(3,w)<=floor<=min(dt,max(3,w+1))
        assert 0<=d32<=ld<=1 and 0<=rep<=learned<=1
        assert 0<=depth<=nodes<=4 and 0<=hidden<=leaves<=6 and 0<=lateL<=lateN<=leaves
        assert bool(lateN)==bool(last) and bool(lateL)==bool(lload)
        assert 0<=lload<=last and ahead<=done and done>=depth+2 and offset>=0
        assert instant<=early<=moved<=done
        if rep:assert nodes and leaves<=3
        if not last:assert done==depth+2
        if lateN==lateL==1:
            # For a single delayed leaf all other path times are unchanged.
            # Re-derive both sensitivities from the recorded AGU, base and total latency.
            assert instant==depth+2
            def recompute(launch):
                shift=max(0,ag-max(launch+1,base)-1)
                return max(instant,done-shift)
            assert moved==recompute(loff) and early==recompute(0)
        else:
            assert moved==early==instant==done
        if d32:
            assert direct[p].pop(ordinal+1)==(pc,rn,ex,rn+w)
        else:assert ordinal+1 not in direct[p]
        # All times here are relative to branch rename. Saturating earlier sources at 0
        # retains the ready predicate for the ordinary one-tick compare baseline.
        goal=min(dt,w+1)-2
        arith=bool(not ld and fresh)
        elig=bool(arith and rep)
        primary=bool(elig and not lateN and done<=goal)
        for q in (6,12):
            c['late'+str(q)]+=dt>=q;c['primary'+str(q)]+=dt>=q and primary
        if dt<8:continue
        c.update(late=1,ld32=d32,direct_load=ld,ready_rn=w==0,both_ready=both,latest_eq_ex=w==dt,
            residual_le1=dt-floor<=1,residual_ge3=dt-floor>=3,late_ticks=dt,operand_ticks=w,
            residual_ticks=dt-floor,floor_ticks=floor-w,arithmetic=arith,repeat=rep and not ld,
            no_repeat_need=arith and nodes>0 and leaves<=3 and not lateN and done<=goal)
        if not elig:continue
        c.update(repeat_arithmetic=1,frontier_ready=lateN==0,frontier_load=lateL>0,last_load=lload==last and lload>0,
            stale_version=hidden>0,ex_only=not lateN and done<=dt-2,primary=primary,
            primary_visible=primary and not hidden,primary_multiple=primary and nodes>1,loose=done<=goal,earlier=ahead<=goal)
        if lateL==lateN==1:
            assert lload==last>0 and ag>0 and loff>=0
            service=loff+lload-ag
            assert service>=2 and instant==depth+2
            c.update(one_load=1,load_address_by_rn=ag<=loff,base_by_rn=base<=loff,load_wb_after_rn=lload,
                address_after_rn=max(0,ag-loff),service_ticks=service,base_after_rn=max(0,base-loff),
                load_service_ge4=service>=4,observed=done<=goal,branch_launch=moved<=goal,load_launch=early<=goal,ideal_value=instant<=goal)
    assert not direct[p]
    assert c['late']<=late and c['primary']<=c['no_repeat_need']
    assert c['late_ticks']==c['operand_ticks']+c['floor_ticks']+c['residual_ticks']
    c['passes']=c['primary']*4000>=n
    rows.append((meta['group'],p,c))
total=defaultdict(Counter)
for g,p,c in rows:total[g].update(c);total['all'].update(c)
def save(name,keys,rs):
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['group','program']+keys)
    for g,p,c in rs:w.writerow([g,p]+[int(c[k]) for k in keys])
    path=d/name
    if write:path.write_text(buf.getvalue())
    assert path.read_text()==buf.getvalue()
save('programs.csv',fields+['passes'],rows)
save('summary.csv',fields+['passes'],[(g,'TOTAL',c) for g,c in total.items()])
save('indirect.csv',['repeat_arithmetic','frontier_load']+extra,rows+[(g,'TOTAL',c) for g,c in total.items()])
big=max(rows,key=lambda x:x[2]['primary'])
t=total['all'];x=t-big[2]
rate=x['primary']*1000/x['instructions']
test=t['passes']>=6 and len({g for g,p,c in rows if c['passes']})>=2 and rate>=0.10
print('PASS',len(rows),'programs;',t['primary'],'qualifying,',t['passes'],'apps reaching threshold, rate after omitting',big[1],rate,'per thousand, gate',test)
