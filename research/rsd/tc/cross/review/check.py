#!/usr/bin/env python3
"""Standalone audit. No imports from the analysis or simulator."""
from collections import Counter, defaultdict
import csv, hashlib, lzma, math, re, statistics, tarfile
from pathlib import Path

assert __debug__
root = Path(__file__).resolve().parents[1]
old = root.parent / 'second'
sources = {'old45': ('core', 'loop', 'old45', 45),
           'new9': ('validation','validation','new9',9),
           'eight': ('blind','blind','confirmation',8)}
modes = ('exit','literalE')


def table(rel, cols='program mode'):
    with (root/(rel+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    records = {tuple(r[k] for k in cols.split()):r for r in rows}
    assert len(rows)==len(records)
    return records


def load(path, suffix='.log'):
    out = {}
    with tarfile.open(path.with_suffix('.tar.xz'),'r|xz') as ar:
        for f in ar:
            if f.name.endswith(suffix):
                assert f.isfile() and f.name not in out
                out[f.name] = ar.extractfile(f).read()
    return out


def col_int(row, keys):
    return [int(row[k]) for k in keys.split()]


def key(bank, pc, h, literal):
    # Re-evaluate changed inputs and mismatches directly, one outcome bit at a time.
    n = 2 << bank
    if literal and n==32:
        bits = [(h>>i)&1 for i in range(64)]
        first = next((i for i in range(12,63) if bits[i]!=bits[i-12]), 63)
        if first>=32:
            h ^= (159-first)<<24
    r,t = (pc ^ (pc>>8) ^ (pc>>16))&255, pc&511
    for j in range(n):
        if (h>>j)&1:
            r ^= 1<<(j%8)
            t ^= (1<<(j%9)) ^ (1<<(((j-1)%n)%9))
    return r*512+t


def events(name, ctrl, dig, expected, marker, literal):
    # Restore the ordered event lines and independently hash both capture versions.
    meta, blob = lzma.decompress((root/'probe/logs'/(name+'.xz')).read_bytes()).split(b'\n',1)
    n,w,checksum = meta.split()
    n,w = int(n),int(w)
    matrix = bytearray(n*w)
    for j in range(w):
        matrix[j::w] = blob[j*n:(j+1)*n]
    body = blob[n*w:]
    del blob
    assert int(dig['delta_flags'])==0
    lines = iter(matrix.splitlines(keepends=True))
    digest, original = hashlib.sha256(), hashlib.sha256()
    residual = bytearray()
    count, total = Counter(), Counter()
    marks, rect, when = [], {}, 0
    for record in body.splitlines(keepends=True):
        if record==b'P\n':
            record=next(lines)
            (_,bank,start,pc,h,rkey,epoch,owner,prior,service,up,wkey,at_read,at_write,tag,flags)=record.split()
            assert record.startswith(b'P ') and len(record)==w
            flags, service = int(flags,16),int(service,16)
            assert service>when
            when=service
            count['tagged']+=1
            changed = rkey!=wkey
            replacement = epoch!=at_read
            bad = (int(wkey,16)&511)!=int(tag,16)
            if replacement: count['replaced']+=1
            if h!=up: count['different_input']+=1
            if changed: count['altered']+=1
            if bad:
                assert changed or replacement
                count['late']+=1
                count['evict_only']+=not changed
                count['miskey_only']+=not replacement
                count['late_error']+=((flags>>2)^(flags>>5))&1
            elif replacement and not changed:
                count['same_tag']+=1
            if flags&64:count['regular']+=1
            if bad or changed or name.startswith('rectpack_'):
                b,begin,p,x,k,e,o,y,u,l,i,j,v = [int(z,16) for z in
                    (bank,start,pc,h,rkey,epoch,owner,prior,up,wkey,at_read,at_write,tag)]
                assert e<begin<service and i>=e and max(i,j)<service
                assert k==key(b,p,x,literal) and l==key(b,p,u,literal)
                assert (key(b,o,y,literal)==k if e else o==y==(k&511)==0)
                if bad:
                    marks.append([service,b,p,u,l>>9,l&511,v,begin,e,i,j,int(changed),int(replacement),(flags>>2)&1])
                if name.startswith('rectpack_') and 31900<=begin<32600:
                    rect[begin]=(b,p,x,k,e,o,y,service,u,l,i,j,v,flags)
        elif record.startswith(b'B '):
            count['base']+=1
        elif record.startswith(b'W '):
            b,writes,_ = map(int,record.split()[1:])
            total[b]=writes
        elif not record.startswith(b'D '):
            residual.extend(record)
        digest.update(record)
        if not record.startswith(b'D '):
            original.update(record)
    assert next(lines,None) is None
    assert digest.hexdigest()==checksum.decode()==dig['corrected_sha256']
    assert original.hexdigest()==dig['first_sha256']
    assert count['tagged']==n and total[0]==n+count['base']==int(expected['updates'])
    assert len(total)==6 and residual==ctrl
    for attr in 'replaced different_input altered late late_error evict_only miskey_only same_tag regular'.split():
        assert count[attr]==int(expected[attr]), (name,attr,count[attr],expected[attr])
    assert bool(marks)==bool(marker)
    if marks:
        assert marks[0]==[int(val,16 if k=='history' else 10) for k,val in marker.items()
                          if k not in ('group','program','mode')]
    return count, marks, rect


def read(data, ref=None):
    lines = data.decode().splitlines()
    assert lines[-1].startswith('OBS ')
    obs = {k:int(v) for k,v in (kv.split('=') for kv in lines[-1].split()[1:])}
    assert obs['count']==obs['retired'] and 0<obs['first']<=obs['cycles']
    assert lines.count('TC_CHECK retired={retired} cond={cond} errors={errors} done=1'.format(**obs))==1
    pcs = {}
    for line in lines:
        if line.startswith('SITE '):
            pc,n,t,e,w = map(int,line.split()[1:])
            assert pc not in pcs and 0<=t<=n and 0<=w<=t and 0<=e<=n-w
            pcs[pc]=n,t,e,w
    assert [sum(a[i] for a in pcs.values()) for i in (0,2,3)]==[obs[k] for k in ('cond','errors','targets')]
    control = obs['retired'], {k:a[:2] for k,a in pcs.items()}
    if ref is None:return control
    assert ref==control
    return obs,pcs


def numeric(raw, kind):
    return [[int(v) for v in l.split()[1:]] for l in raw.splitlines() if l.startswith(kind+b' ')]


def records(raw):
    return raw[raw.index(b'TC_CHECK '):]


def inspect():
    first=load(root/'first/first')
    replay=load(root/'first/replay')
    assert (len(first),len(replay))==(61,4)
    dig=table('probe/digests')
    probe=table('probe/programs')
    targets=table('probe/first')
    cases=table('first/interventions','program mode mask')
    results=table('first/results')
    full=table('guard/results')
    counts=table('guard/events')
    traces=table('first/trace','mode')
    assert len(dig)==len(probe)==len(counts)==124 and len(targets)==55
    stats=Counter()
    by_group=defaultdict(dict)
    for group,(d,ctrl,ext,size) in sources.items():
        native=load(old/d/'native')
        base=load(old/ctrl/'guard','_exit.log')
        base.update(load(old/'exits'/ext,'_literalE.log'))
        whole=load(root/'guard'/group)
        assert 2*len(native)==2*size==len(base)==len(whole)
        for name,data in base.items():
            p,m=name[:-4].rsplit('_',1)
            ref=read(native[p+'_native.log'])
            if m=='exit':
                data=data.replace(b'TC_SHORT W=32 K=24 P=12 enabled=0\n',b'TC_SHORT W=32 K=24 P=12 enabled=0\nQUANT 0\n')
            bit=int(m=='literalE')
            assert data.startswith(('TRIP 1\nTC_HISTORY W=64 K=56 P=12 enabled=0\nTC_LOCAL cap=63 enabled=%d\nTC_SHORT W=32 K=24 P=12 enabled=%d\nQUANT 0\n'%(bit,bit)).encode())
            row=dig.pop((p,m))
            assert row['group']==group
            c,marks,rect=events(name[:-4],data,row,probe.pop((p,m)),targets.pop((p,m),None),bit)
            stats.update(c)
            lag=sum(n for n,taken in ref[1].values())-c['tagged']-c['base']
            assert lag in (0,1)
            stats['one_short']+=lag
            guard=whole[name]
            skipped=numeric(guard,b'GUARD')
            assert len(skipped)==5
            suppress=sum(k[0] for k in skipped)
            assert col_int(counts.pop((p,'guard_'+m)), 'skipped native_mismatch')==[suppress,len(marks)]
            guard=re.sub(rb'^GUARD .*\n',b'',guard,flags=re.M)
            assert bool(suppress)==bool(marks)
            isolated=data
            if not marks:
                assert data==guard
                stats['reuse']+=1
            else:
                for mask in (range(4) if p=='rectpack' else [3]):
                    fname=f'{p}_{m}_{mask}.log'
                    raw=first.pop(fname)
                    job=cases.pop((p,m,str(mask)))
                    assert [int(job[k],16 if k=='history' else 10) for k in
                            'cycle bank pc history row requested present start allocation last_at_read_row last_at_request_row changed evicted actual'.split()]==marks[0]
                    s=numeric(raw,b'STALE')
                    first_bad=marks[0]
                    t,b,pc,h,r,requested,incumbent=first_bad[:7]
                    assert [l for l in raw.splitlines() if l.startswith(b'TARGET ')]==[f'TARGET {t} {b} {pc} {h:016x}'.encode()]
                    assert s[0]==[t,r,requested,incumbent,mask]+col_int(job,'counter useful useful_write trained_correct')+[first_bad[-1]]
                    assert [z[4] for z in s[1:]]==[0]*(len(s)-1)
                    assert all(z[2]!=z[3] for z in s)
                    trial=re.sub(rb'^(?:TARGET|STALE) .*\n',b'',raw,flags=re.M)
                    obs,sites=read(trial,ref)
                    ref_obs,_=read(data,ref)
                    assert col_int(job,'stale_count cycles errors delta_cycles delta_errors equal_all')==[
                        len(s),obs['cycles'],obs['errors'],obs['cycles']-ref_obs['cycles'],obs['errors']-ref_obs['errors'],
                        int(records(trial)==records(guard))]
                    if mask==3:
                        isolated=trial
                        stats['equal_guard']+=records(trial)==records(guard)
                        stats['cycle_change']+=obs['cycles']!=ref_obs['cycles']
                        stats['error_count_change']+=obs['errors']!=ref_obs['errors']
                        stats['site_change']+=sites!=read(data,ref)[1]
                        if suppress==1:assert trial==guard
                    if p=='rectpack':
                        assert trial==(guard if mask&1 else data)
                        if not mask&1:
                            assert [z[:4]+[z[-1]] for z in s]==[[y[0],*y[4:7],y[-1]] for y in marks]
                        if mask in (0,3):
                            track=replay.pop(fname)
                            assert re.sub(rb'^TRACK .*\n',b'',track,flags=re.M)==raw
                            if mask==0:before=numeric(track,b'TRACK')
                            else:join(before,numeric(track,b'TRACK'),rect,first_bad,traces.pop((m,)))
            for prefix,log in [('',data),('guard_',guard),('first_',isolated)]:
                label=prefix+m
                obs,sites=read(log,ref)
                by_group[group][p,label]=obs,sites
                assert log.splitlines()[:5]==data.splitlines()[:5] and b'AUDIT FIFO' not in log
                row=results.pop((p,label))
                assert int(row['reused'])==(not marks and prefix=='first_')
                assert all(int(row[k])==v for k,v in obs.items())
                if prefix!='first_':
                    gd=full.pop((p,label))
                    assert all(int(gd[k])==v for k,v in obs.items())
        print(group,'checked',size*2,'baseline and all-event pairs',flush=True)
    assert not any([first,replay,dig,probe,targets,cases,results,full,counts,traces])
    print(dict(stats))
    return by_group


def join(before,after,probe,mark,tr):
    # TRACK payload after tick: counter tag useful write trainingValid pc row tag id taken
    # allocation lookupValid pc row tag read191 hit3 bit3 selected vote alt
    t,bank,pc,h,r,req,tag,start,epoch,replace,resident,changed,evicted,actual=mark
    assert [bank,pc,r,req,tag,start,replace,resident,changed,evicted,actual]==[3,2960,191,419,185,t-22,t-20,t-20,0,1,0]
    assert [row[0] for row in before]==[row[0] for row in after]==list(range(t-24,t+10001))
    left,right=({row[0]:row for row in stream} for stream in (before,after))
    def first(j):
        return next(i for i in left if left[i][j]!=right[i][j])
    vote=first(20)
    assert (first(4),first(1),first(18))==(t,t+2,t+147)
    assert (first(14),first(15),first(19),first(13))==(vote,vote,vote+2,vote+11)
    assert before[:24]==after[:24]
    for stream,mask in [(left,0),(right,3)]:
        assert stream[start][12:17]==[1,2960,191,419,1] and stream[start+1][19]==3
        assert stream[replace][4:12]==[1,1,3306,191,185,2,0,1]
        assert stream[t][1:12]==[1,185,0,int(mask==0),1,2960,191,419,3,0,0]
        assert stream[t+88][4:12]==[1,1,3306,191,185,3,1,0]
        assert [i for i in range(t+1,vote+1) if stream[i][4]]==[t+88]
        assert all(stream[i][2]==185 for i in range(t,vote+1))
        assert stream[t+2][1]==int(bool(mask)) and stream[t+90][1]==1+int(bool(mask))
        assert all(not stream[i][17] for i in range(t+147,vote) if left[i][18]!=right[i][18])
        assert stream[vote-1][12:17]==[1,3306,191,185,1]
        assert stream[vote][17:22]==[1,int(bool(mask)),3,int(bool(mask)),1]
    assert col_int(tr, 'lookup replacement stale first_state increment first_changed_bit first_changed_prediction delay')==[
            start,replace,t,t+2,t+88,t+147,vote,vote-t]
    for tick,addr,off,tag,origin,train,y in [(start,2960,5,419,epoch,t,0),
             (t+64,3306,3,185,replace,t+88,1),(vote-1,3306,3,185,replace,vote+23,1)]:
        k,p,x,key0,alloc,owner,oldx,service,up,key1,i,j,v,f=probe[tick]
        assert (k,p,owner,x&65535,alloc,service)==(3,addr,addr,oldx&65535,origin,train)
        assert x==up and key0==key1==191*512+tag
        assert (f>>12)&7==(f>>9)&7==(f>>16)&7==off
        assert f&0x1c0==0x1c0 and f&0x80028==0 and (f>>2)&1==y
    assert probe[vote-1][2]==0x2f83e1c400e07821 and probe[vote-1][6]==0x6204c60860e07821
    print(tr['mode'],'stale',t,'first changed TAGE vote',vote,'baseline train',vote+23)


def aggregate(data):
    def geometric(ratios):
        return 100*(math.prod(ratios)**(1/len(ratios))-1)
    for directory,num in [('first',18),('guard',12)]:
        summary=table(directory+'/summary','group mode base')
        assert len(summary)==num
        for (group,m,base),row in summary.items():
            g=data[group]
            pairs={p:(record, g[p,base]) for (p,k),record in g.items() if k==m}
            assert len(pairs)==sources[group][-1]
            ratios={p:a['cycles']/b['cycles'] for p,((a,_),(b,_)) in pairs.items()}
            changes=[100*(r-1) for r in ratios.values()]
            omitted=[geometric([v for k,v in ratios.items() if k!=p]) for p in ratios]
            per_pc=[sites[k][2]-other[k][2] for (_,sites),(_,other) in pairs.values() for k in sites]
            compare=dict(cycles=geometric(list(ratios.values())),median=statistics.median(changes),
                         wins=sum(x<0 for x in changes),ties=changes.count(0),losses=sum(x>0 for x in changes),
                         loo_min=min(omitted),loo_max=max(omitted),
                         gross_saved=-sum(x for x in per_pc if x<0), gross_added=sum(x for x in per_pc if x>0),
                         sites_better=sum(x<0 for x in per_pc),sites_worse=sum(x>0 for x in per_pc))
            for k in 'errors targets redirects memory ordering branch'.split():
                compare[k]=sum(a[k]-b[k] for (a,_),(b,_) in pairs.values())
            assert sum(per_pc)==compare['errors']
            for k,v in compare.items():
                assert abs(v-float(row[k]))<0.000000051,(k,v,row[k])
            if group=='eight' and m.endswith('literalE') and base.endswith('exit') and (directory=='first' or m.startswith('guard')):
                sub=[v for k,v in ratios.items() if k!='rectpack']
                print(f'{m}/{base}: all {compare["cycles"]:+.7f}% omit rectpack {geometric(sub):+.7f}%')
    g=data['eight']
    for m in modes:
        (x,a),(y,b)=g['rectpack',m],g['rectpack','first_'+m]
        delta={k:b[k][2]-a[k][2] for k in a}
        print(m,'rectpack cycles',y['cycles']-x['cycles'],'errors',sum(delta.values()),
              'at PC 5928',delta[5928],'at PC 6612',delta[6612],
              'other sites',sum(delta.values())-delta[5928]-delta[6612],
              'largest',sorted(delta.items(),key=lambda kv:-abs(kv[1]))[:4])


def cycle_counts():
    # Substitute analytic per-block counts. No joint-state simulation.
    rows=table('cycles/witness','width threshold extra_blocks')
    assert len(rows)==180
    for (ws,hs,ms),row in rows.items():
        w,h,m=map(int,(ws,hs,ms))
        assert w>=2 and h>=2 and m>=-1
        blocks=1 if m<0 else m+h+1
        extra=0 if m<0 else m+h
        expected=[(2*w+1)*blocks+extra,blocks,extra,blocks,0 if m<0 else blocks+m]
        assert col_int(row,'period static_raw static_repeat adaptive_raw adaptive_repeat')==expected
    print('cycle counts agree with analytic formula on',len(rows),'rows')


if __name__=='__main__':
    cycle_counts()
    aggregate(inspect())
