"""Replay the causal confidence tables from the selected-redirect stream."""
from pathlib import Path
import csv,io,tarfile,re,sys,hashlib,heapq,collections
from run import d,inputs,programs,rsd
assert __debug__
archive=d/'observations.tar.xz'
write=sys.argv[1:]==['--write']
if write:
    archive=d/'rechecked.tar.xz'
    with tarfile.open(archive,'w:xz',preset=3) as t:
        for g,r in inputs():
            p=r['program']+'.log'
            b=(d/'work'/p).read_bytes()
            assert b.count(b'OBS cycles=')==1
            info=tarfile.TarInfo(p);info.size=len(b)
            t.addfile(info,io.BytesIO(b))
def logs(path):
    with tarfile.open(path,'r:xz') as t:return {f.name[:-4]:t.extractfile(f).read() for f in t}
refs=logs(rsd/'horizon/load/captures.tar.xz')
old={r['program']:r for r in csv.DictReader((rsd/'horizon/recovery/trials.csv').open())}
prior={ln.split()[1][:-4]:ln.split()[0] for ln in (d/'original.sha256').read_text().splitlines()}
samples=logs(archive)
assert len(samples)==23
policies=['always','pair','older','age']
fields='retired cycles errors redirects conditional simultaneous none multiple duplicate cues survived executions positives ge1 ge2 ge3 ge4 ge6 ge10'.split()
for m in policies:fields.extend([m+'_alarms',m+'_miss',m+'_actionable'])
work='retired cycles conditional kept killed censored killed_cond killed_indirect killed_return killed_order killed_memory unique_indirect unique_cond killed_one killed_two killed_threeplus killed_cond_fiveplus killed_no_pending killed_multiple killed_early_single interval_ticks front replay rename active_rename'.split()
totals={g:collections.Counter() for g in programs}
rows=[]
def validate(g,p,meta):
    log=samples.pop(p)
    evidence=re.findall(rb'^W (.*)$',log,re.M)
    log=re.sub(rb'^W .*\n',b'',log,flags=re.M)
    assert hashlib.sha256(log).hexdigest()==prior[p]
    ref=refs[p]
    assert re.sub(rb'^(D |E |TOTAL ).*\n',b'',log,flags=re.M)==re.sub(rb'^MISS .*\n',b'',ref,flags=re.M),p
    right=re.findall(rb'^MISS (\d+) (\d+) (\d+)$',ref,re.M)
    assert right==re.findall(rb'^D (\d+) (\d+) (\d+)$',log,re.M)
    mis={(int(n)+1,int(pc),int(t)) for n,pc,t in right}
    obs,=re.findall(rb'^OBS (.*)$',log,re.M)
    c=collections.Counter({k.decode():int(v) for k,v in re.findall(rb'(\w+)=(\d+)',obs)})
    assert int(meta['instructions'])==c['retired'] and len(mis)==c['errors']
    total,=re.findall(rb'^TOTAL (.*)$',log,re.M)
    a,c['simultaneous'],c['conditional']=map(int,total.split())
    assert a==c['redirects'],(p,a,c['redirects'])
    if p in old:assert c['conditional']==int(old[p]['conditional'])
    ev=[list(map(int,k.split())) for k in re.findall(rb'^E (.*)$',log,re.M)]
    assert c['conditional']==len(ev)
    decisions={v[0]:v[1] for v in ev}
    assert len(evidence)==len(ev)
    committed=[]; indirect=set(); branch=set()
    for i,(w,r) in enumerate(zip(evidence,ev)):
        commit,killed,why,stop,front,replay,rename=map(int,w.split())
        tick,pc,cause,k,first=r[:5]
        assert tick<stop<=c['cycles']+1
        if i+1<len(ev):assert stop<=ev[i+1][0]
        span=stop-tick-1
        assert front<=span and replay<=span and rename<=4*span
        if commit:
            assert not killed and tick<commit<=c['cycles'];c['kept']+=1
            committed.append((pc,commit))
        elif killed:
            assert stop<=killed<=c['cycles']
            assert why<6
            late=why in [1,2]
            if late:
                assert killed in decisions
                branch.add(killed)
            if why==4:indirect.add(killed)
            c['killed_indirect']+=why==4
            c['killed_return']+=why==3
            c['killed_order']+=why==0
            c['killed_memory']+=why==5
            c['killed']+=1;c['killed_cond']+=late
            gap=killed-tick
            c['killed_one']+=gap==1;c['killed_two']+=gap==2;c['killed_threeplus']+=gap>=3
            c['killed_cond_fiveplus']+=late and gap>=5
            c['killed_no_pending']+=not k
            c['killed_multiple']+=k>1
            c['killed_early_single']+=first
            c['interval_ticks']+=span
            c['front']+=front;c['replay']+=replay;c['rename']+=rename;c['active_rename']+=rename!=0
        else:c['censored']+=1
    c['unique_indirect']=len(indirect)
    c['unique_cond']=len(branch)
    assert sorted(committed)==sorted((a,b) for _,a,b in mis)
    assert c['kept']==c['errors'] and c['conditional']==c['kept']+c['killed']+c['censored']
    tab={q:[1]*64 for q in policies}
    pending=[]; seen=set(); t0=0
    for t,y,cause,k,new,x,b,gap,ex,miss,ret,n in ev:
        assert t0<t<=c['cycles'] and cause in (1,2) and y%2==0
        t0=t
        if k!=1:
            assert not any((new,x,b,gap,ex,miss,ret,n))
            c['none' if not k else 'multiple']+=1
            continue
        assert b<t and 0<gap<64 and x%2==0
        if not new:
            assert not any((ex,miss,ret,n))
            c['duplicate']+=1
            continue
        assert not ex or t<ex<=c['cycles']
        assert not miss or ex
        assert bool(n)==bool(ret)
        if n:
            assert n<=c['retired'] and t<ex<ret and n not in seen
            assert bool(miss)==((n,x,ret) in mis)
            seen.add(n)
            if miss:assert decisions.get(ex+1)==x
        live=bool(n);positive=bool(live and miss)
        lead=ex-t if positive else 0
        c['cues']+=1;c['survived']+=live;c['executions']+=bool(ex);c['positives']+=positive
        for i in [1,2,3,4,6,10]:c['ge'+str(i)]+=lead>=i
        while pending and pending[0][0]<t:
            _,_,a,truth=heapq.heappop(pending)
            for m,j in a.items():tab[m][j]=max(0,min(3,tab[m][j]+(1 if truth else -1)))
        indexes={'pair':((x^y)>>2)&63,'older':(x>>2)&63,'age':((x>>2)^(t-b))&63}
        for m in policies:
            if m=='always' or tab[m][indexes[m]]==3:
                c[m+'_alarms']+=1
                c[m+'_miss']+=positive
                c[m+'_actionable']+=lead>=3
        if live:heapq.heappush(pending,(ret,n,indexes,miss))
    assert c['cues']+c['duplicate']+c['none']+c['multiple']==len(ev)
    assert c['ge3']==c['always_actionable']<=c['positives']<=c['errors']
    return c
for g,r in inputs():
    p=r['program'];c=validate(g,p,r)
    totals[g].update(c);rows.append((g,p,c))
assert not samples
def check(name,header,records):
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n');w.writerow(header);w.writerows(records)
    path=d/name
    if write:path.write_text(out.getvalue())
    assert path.read_text()==out.getvalue(),name
check('programs.csv',['group','program']+fields,[[g,p]+[c[k] for k in fields] for g,p,c in rows+[(g,'TOTAL',c) for g,c in totals.items()]])
check('activity.csv',['group','program']+work,[[g,p]+[c[k] for k in work] for g,p,c in rows+[(g,'TOTAL',c) for g,c in totals.items()]])
summary=[];advance=True
for g,c in totals.items():
    scores={}
    for m in policies:
        a,z,w=[c[m+'_'+k] for k in ('alarms','miss','actionable')]
        prec=w/a if a else 0;rate=1000*w/c['retired']
        by=[(b[m+'_actionable'],p,b['retired']) for h,p,b in rows if g==h]
        apps=sum(4000*x>=i for x,p,i in by)
        top=max(by)
        scores[m]=(prec,w)
        summary.append([g,m,a,z,w,f'{prec:.6f}',f'{rate:.6f}',apps,top[1],top[0]])
        if m=='pair':advance &= prec>=.9 and rate>=.25 and apps>=3
    a,x=scores['pair']
    for m in ['age','older']:
        b,y=scores[m];advance &= x>y and a+.02>=b
check('summary.csv','group policy alarms positive actionable precision per_kinst reaching top top_actionable'.split(),summary)
if write:archive.replace(d/'observations.tar.xz')
print('PASS',len(rows),'programs',sum(c['cues'] for c in totals.values()),'first cues','ADVANCE' if advance else 'STOP')
