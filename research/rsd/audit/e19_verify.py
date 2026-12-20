"""Check E18/E19 independently using archived observer records.

python3 -B audit/e19_verify.py [--raw /tmp/rsd-e18]
The raw option also checks all 33 original logs, register dumps, image digests
and ordinal references. No experiment driver or simulator is invoked.
"""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import lzma
from pathlib import Path
from struct import pack, iter_unpack

ROOT=Path(__file__).resolve().parents[1]
STATS={
    'RETIRE_STATS': 'conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched',
    'SERVICE_STATS': 'accepted serviced pending peak overflow queued provider_changed provider_skipped',
    'HYBRID_STATS': 'updates disagreements global_correct'
}
KEEP=('B18 ','T18 ','B19 ','T19 ','HYBRID_STATS ','SERVICE_STATS ','RETIRE_STATS ','Elapsed cycles:','Simulation result:')
NAMES=('observations','hybrid','global')


def check(value,reason):
    if not value:
        raise ValueError(reason)


def read(path):
    with (ROOT/path).open() as f:
        return list(csv.DictReader(f))


def index(path,*fields):
    rows=read(path)
    data={tuple(r[x] for x in fields):r for r in rows}
    check(len(data)==len(rows),path)
    return data


def groups():
    with lzma.open(ROOT/'e19/observations.txt.xz','rt') as f:
        key=None
        for line in f:
            if line.startswith('RUN '):
                if key is not None:
                    yield key,buf
                key=tuple(line.split()[1:])
                buf=[]
            else:
                check(key and line.startswith(KEEP),'unknown observation record')
                buf.append(line)
        if key is not None:
            yield key,buf


def sat(v,taken):
    return (1,2,3,3)[v] if taken else (0,0,1,2)[v]


def trace_digest(events):
    return sha256(b''.join(pack('<IB',pc,outcome) for pc,outcome in events)).digest()


def raw_check(raw,name,mode,lines,anchor,ref,trace):
    d=raw/mode/name
    buf=(d/'sim.log').read_text().splitlines(keepends=True)
    check([s for s in buf if s.startswith(KEEP)]==lines,'packed events differ from original')
    check(sha256((d/'code.hex').read_bytes()).hexdigest()==anchor['sha256'],'image')
    values=[int(s,16) for s in (d/'reg.out.hex').read_text().split()]
    check(values==[int(s,16) for s in ref['x0_through_x31'].split()]+[0x1004]+[0]*32,'registers')
    expected=['PROBE bits 10 reread 0','E12 1 0','JUMP 2','SETTING -1 455 0',
              'MDMODE 0 PRESET -1 -1 -1 -1','HYBRID '+('3' if mode=='global' else '1'),
              'TAGSTATS 1 0 0 0','ERASED 0','PC reached PC_GOAL: 80001004']
    for text in expected:
        check(buf.count(text+'\n')==1,text)
    nums={line.split(':')[0]:int(line.split(':')[1]) for line in buf if line.startswith('Num of ')}
    for key,label in [('instructions','committed RISC-V-ops'),('branch_recoveries','branch prediction misses'),
                      ('decode_flushes','branch prediction misses detected on decode'),
                      ('memory_recoveries','memory dependency prediction misses')]:
        check(int(anchor[key])==nums['Num of '+label],key)
    payload=(raw/'trace0'/(name+'.br')).read_bytes()
    check(sha256(payload).hexdigest()==trace[2] and len(payload)==int(trace[1])*9,'RV32 trace')
    check(int(trace[0])==int(ref['instructions'])==int(anchor['instructions']),'instruction total')
    seq=list(iter_unpack('<IIB',payload))
    check(0<seq[0][1] and seq[-1][1]<=int(trace[0]) and
          all(a[1]<b[1] for a,b in zip(seq,seq[1:])),'ordinal order')
    return trace_digest((pc,y) for pc,_,y in seq)


def parse(lines,mode,anchor):
    check(lines.count('Simulation result: pc_goal\n')==1,'termination')
    check(lines.count('Elapsed cycles: '+anchor['cycles']+'\n')==1,'cycles')
    for label,keys in STATS.items():
        check(lines.count(label+' '+' '.join(anchor[k] for k in keys.split())+'\n')==1,label)
    retire=[]
    service=[]
    old=mode=='observations'
    for line in lines:
        if line[0] not in ('B','T'):
            continue
        fields=line.split()
        tag=fields.pop(0)
        check(tag[1:]==('18' if old else '19'),'observer version')
        r=tuple(map(int,fields))
        if tag[0]=='B':
            check(len(r)==8 and 0<=r[3]<1024 and 0<=r[4]<4 and
                  all(v in (0,1) for v in r[5:]) and (r[5]^r[6])==r[7],'direction vs resolution')
            retire.append(r)
        else:
            if old:
                # Align the E18 picosecond clock with the E19 post-reset clock.
                clock,rem=divmod(r[0]-160160000,16000)
                check(rem==0,'clock conversion')
                r=(clock,-1,*r[1:])
            check(len(r)==9 and 0<=r[3]<1024 and 0<=r[4]<4 and r[5] in (0,1),'training record')
            check(not service or service[-1][0]<r[0],'more than one service per edge')
            service.append(r)
    check(len(retire)==int(anchor['conditional']) and sum(r[7] for r in retire)==int(anchor['direction_miss']),'retirement totals')
    check(len(service)==int(anchor['accepted'])==int(anchor['serviced'])==int(anchor['updates']),'service totals')
    check(anchor['pending']==anchor['unmatched']==anchor['overflow']==anchor['target_miss']=='0','coverage')
    votes=[r for r in service if r[4] in (1,2)]
    check(len(votes)==int(anchor['disagreements']) and
          sum(r[4]>>1==r[5] for r in votes)==int(anchor['global_correct']),'chooser totals')
    return retire,service


def signature(retire,service):
    # E18 and E19 lack the same metadata. Match every field they share.
    a=sha256(b''.join(pack('<6I',*r[2:]) for r in retire)).digest()
    b=sha256(b''.join(pack('<8I',r[0],*r[2:]) for r in service)).digest()
    return a,b


def check_e18(name,retire,service,programs,sites):
    counts=defaultdict(Counter)
    h=0
    for clk,sid,pc,history,pair,pred,y,bad in retire:
        check(0<=sid<1024,'serial range')
        a,b=pair%2,pair//2
        counts[pc].update(count=1,taken=y,pc_miss=a^y,global_miss=b^y,pred_miss=bad,
                          disagree=a^b,wrong_among_disagree=bad*(a^b),overridden_agreement=a==b!=pred,
                          history_diff=h!=history,history_diff_miss=(h!=history)*bad,
                          lost_agreement=a==b==y and bad==1)
        h=(2*h+y)%1024
    check(set(counts)=={int(addr) for p,addr in sites if p==name},'sites')
    total=Counter()
    for pc,row in counts.items():
        observed=sites[name,str(pc)]
        check(all(int(observed[k])==n for k,n in row.items()),(name,pc))
        total.update(row)
    previous={}
    total.update(service_count=len(service),selector_changes=0,selector_cross_pc=0)
    for _,_,pc,_,pair,y,_,_,s in service:
        if pair not in (1,2):
            continue
        i=pc//4%512
        total['selector_cross_pc']+=previous.get(i,pc)!=pc
        previous[i]=pc
        total['selector_changes']+=sat(s,pair//2==y)//2!=s//2
    check(all(int(programs[name,][k])==n for k,n in total.items()),'E18 totals')


def before(history,cycle):
    # Each list records post-service state. Strict predecessor implements a
    # read at the start of the edge, including when that edge also writes.
    return history[bisect_left(history,(cycle,))-1]


def replay(retire,service,forced):
    by_read={r[0]:r for r in retire}
    allkeys={r[1] for r in service}
    check(len(by_read)==len(retire) and len(allkeys)==len(service) and by_read.keys()<=allkeys,'lookup IDs')
    stats=Counter()
    # A counter journal is built independently for each address. The service
    # stream need not be in fetch or retirement order.
    local=defaultdict(lambda:[(-1,2)])
    glob=defaultdict(lambda:[(-1,2,None,None)])
    sel=defaultdict(lambda:[(-1,1)])
    retained=defaultdict(lambda:[(-1,2)])
    private=defaultdict(lambda:[(-1,2)])
    delay=0
    for clk,key,pc,h,pair,y,l,g,c in service:
        check(0<=key//2<clk,'read/service age')
        delay+=clk-key//2
        i=pc//4%512
        j=(pc//4%1024)^h
        check((l,g,c)==(local[i][-1][1],glob[j][-1][1],sel[i][-1][1]),'pre-service state')
        local[i].append((clk,sat(l,y)))
        glob[j].append((clk,sat(g,y),pc,key))
        priv=private[pc,h]
        priv.append((clk,sat(priv[-1][1],y)))
        if key in by_read:
            reliable=retained[j]
            reliable.append((clk,sat(reliable[-1][1],y)))
        if pair in (1,2):
            sel[i].append((clk,sat(c,pair//2==y)))
            stats['votes']+=1
            stats['stale']+=pair!=((l//2)+2*(g//2))
            stats['squashed_votes']+=key not in by_read
    stats['squashed']=len(service)-len(retire)
    stats['mean_delay']=round(delay/len(service),3)
    stats['count']=len(retire)
    result={}
    changed_by_late_read=0
    for _,key,pc,h,pair,y,_,_,_ in service:
        t=key//2
        i=pc//4%512
        j=(pc//4%1024)^h
        lp=before(local[i],t)[1]//2
        _,raw,last,writer=before(glob[j],t)
        gp=raw//2
        check(lp+2*gp==pair,'component directions')
        changed_by_late_read+=before(local[i],t+1)[1]//2+2*(before(glob[j],t+1)[1]//2)!=pair
        if key not in by_read:
            continue
        _,meta,p,h2,both,pred,act,bad=by_read[key]
        check((p,h2,both,act)==(pc,h,pair,y),'retirement identity')
        choose=before(sel[i],t)[1]//2
        check(meta&1==choose and 0<=meta<8,'selector used at fetch')
        hit=meta>>2
        conditional=(meta>>1)&1
        def gate(v):
            return hit * (v if conditional else 1)
        hh=gate(gp if choose else lp)
        gg=gate(gp)
        check(pred==(gg if forced else hh),'post-BTB direction')
        result[key]=(pc,h,y,hh^y,gg^y,hit,gp^y)
        stats.update(btb_miss=1-hit,btb_miss_taken=y*(1-hit),pc_error=gate(lp)^y,
                     global_error=gg^y,miss=bad,global_retired_only=gate(before(retained[j],t)[1]//2)^y,
                     global_private=gate(before(private[pc,h],t)[1]//2)^y,
                     last_other=last not in (None,pc),last_squashed=writer is not None and writer not in by_read,
                     last_other_global_err=(last not in (None,pc))*(gg^y))
    return [result[r[0]] for r in retire],stats,changed_by_late_read


def split(a,b):
    diff=Counter()
    sums=Counter()
    bysite=Counter()
    for (pc,h,y,hh,hg,hit,raw),(p,k,z,gh,gg,otherhit,_) in zip(a,b,strict=True):
        check((pc,y)==(p,z),'ordinal mismatch')
        diff.update(different_history=h!=k,different_btb=hit!=otherhit,direct=hh-hg,
                    other_history=(h!=k)*(hg-gg),same_history=(h==k)*(hg-gg))
        sums.update(HH=hh,HG=hg,GH=gh,GG=gg,help=raw>hg,hurt=raw<hg,
                    hybrid_only=hh>gg,global_only=gg>hh)
        bysite[pc]+=hh-gg
    check(sums['HH']-sums['GG']==diff['direct']+diff['other_history']+diff['same_history'],'partition')
    return diff,sums,bysite


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path)
    raw=parser.parse_args().raw
    refs={r['program']:r for batch in ('workloads','holdout') for r in read(batch+'/reference.csv')}
    anchors={(r['program'],r['predictor']):r for r in read('e17/0/summary.csv')
             if r['jump']=='2' and r['sweep']=='0' and r['predictor'] in ('hybrid','global')}
    sites=index('e18/sites.csv','program','address')
    programs=index('e18/programs.csv','program')
    streams=index('e19/streams.csv','program','mode')
    differences=index('e19/differences.csv','program')
    traces={p:(n,branches,digest) for p,n,branches,digest in
            (line.split() for line in (ROOT/'e18/trace0.log').read_text().splitlines())}
    check(len(refs)==len(programs)==len(differences)==11 and len(anchors)==len(streams)==22,'archive dimensions')
    seen=set()
    event_hash={}
    reference_hash={}
    first={}
    nr=ns=same_edge=0
    print('HH HG GH GG are direction errors. First letter selects the run, second selects the replayed policy.')
    print('program HH HG GH GG HH-HG GH-GG HG-GG_changed_history HG-GG_same_history HG_btb_help HG_btb_hurt H_only G_only')
    for (mode,p),lines in groups():
        check((mode,p) not in seen and mode in NAMES and p in refs,'run key')
        seen.add((mode,p))
        r=anchors[p,'hybrid' if mode=='observations' else mode]
        retired,served=parse(lines,mode,r)
        digest=trace_digest((r[2],r[6]) for r in retired)
        check(digest==reference_hash.setdefault(p,digest),'architectural trajectory')
        if raw:
            check(digest==raw_check(raw,p,mode,lines,r,refs[p],traces[p]),'RV32 reference order')
        nr+=len(retired)
        ns+=len(served)
        if mode=='observations':
            event_hash[p]=signature(retired,served)
            check_e18(p,retired,served,programs,sites)
            continue
        seq,stats,late=replay(retired,served,mode=='global')
        same_edge+=late
        expected=streams[p,mode]
        check(all(float(v)==stats[k] for k,v in expected.items() if k not in ('program','mode')),(p,mode,stats))
        if mode=='hybrid':
            check(event_hash[p]==signature(retired,served),'E18/E19 observer mismatch')
            first[p]=seq
        else:
            diff,sums,pc=split(first.pop(p),seq)
            check(all(int(v)==diff[k] for k,v in differences[p,].items() if k!='program'),(p,diff))
            print(p,*(sums[k] for k in ('HH','HG','GH','GG')),diff['direct'],sums['GH']-sums['GG'],
                  diff['other_history'],diff['same_history'],sums['help'],sums['hurt'],
                  sums['hybrid_only'],sums['global_only'])
            if p=='ud':
                print('ud hybrid minus global at leading sites',*(f'{addr:#x} {delta:+}' for addr,delta in pc.most_common(3)))
    check(len(seen)==33 and not first,'coverage')
    print('Passed',len(seen),'jobs,',nr,'conditional retirements,',ns,'services,',len(sites),'E18 sites.')
    print('E19 service keys with different component pairs if writes precede reads on their edge',same_edge)
    if raw:
        print('All raw logs matched the packed records, E17 controls, final registers and RV32 ordinal traces.')


if __name__=='__main__':
    main()
