"""Reconstruct the two-tick PC-only read and update timeline per folded PC."""
from pathlib import Path
from collections import defaultdict
import csv, hashlib, re, struct, subprocess, sys, tempfile

if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/tc-cross.yYVNyBxk/labels/a_int/labels.bin')
raw=path.read_bytes()
digest=hashlib.sha256(raw).hexdigest()
assert digest=='7ae86ad151a3ed869bffe11c4e2d428d65d95b5134b96ad9e479cac0ca5dd1b0'
meta=next(r for r in csv.DictReader((here.parents[2]/'external/reader.csv').open()) if r['group']=='int')
warm=int(meta['warmup_conditional'])
assert warm==16906
timeline=defaultdict(list)
last_seq=last_t=-1
full=wrong=early=tail=warm_by_id=0
lo=1<<63
hi=0
for count,(seq,pc,t,ex,slow,truth) in enumerate(struct.iter_unpack('<6Q',raw),1):
    assert seq>last_seq and t>=last_t and pc%4==0
    assert slow<=1 and truth<=1 and (ex==0 or ex>=t)
    last_seq,last_t=seq,t
    full+=slow!=truth
    warm_by_id+=seq<400000
    if count>warm:
        wrong+=slow!=truth
        early+=bool(ex and ex<t+2 and slow!=truth)
        tail+=ex==0
    if ex:lo,hi=min(lo,ex-t),max(hi,ex-t)
    # Sorting each independent counter's complete timeline puts reads first.
    bucket=timeline[pc//4%2048]
    if count>warm:bucket.append((t,0,count,slow,truth))
    bucket.append((t+2,1,count,slow,truth))
    if ex:bucket.append((ex,2 if ex>=t+2 else 3,count,slow,truth))
assert count==int(meta['conditional'])==310089 and full==10754 and full-wrong==84
assert lo>2  # No execution before or at the slow update in this stream.
print('a_int sha256',digest)
print('predictions',count,'warm conditional',warm,'seq below 400000',warm_by_id,'full slow errors',full)
print('observed execution callback lag range',lo,hi,'distinct counters',len(timeline))
scores=[[0]*4 for i in range(6)]
def adjust(x,b):
    return min(3,x+2) if b else max(-3,x-2)
read_write=multi_write=execute_reorder=0
for events in timeline.values():
    states=[-1]*6
    read_tick=write_tick=ex_id=-1
    for t,kind,num,p,y in sorted(events):
        if kind==0:
            read_tick=t
            for x,stat in zip(states,scores):
                fast=x>0
                stat[0]+=fast!=p
                stat[1]+=fast!=y
                stat[2]+=fast!=y and p==y
                stat[3]+=fast==y and p!=y
            continue
        read_write+=read_tick==t
        multi_write+=write_tick==t
        write_tick=t
        if kind==1:
            for i in (0,2,3,4,5):states[i]=adjust(states[i],p)
        else:
            execute_reorder+=num<ex_id
            ex_id=num
            states[1]=adjust(states[1],y)
            if p==y or kind==3:continue
            states[2]=adjust(states[2],y)
            states[3]=adjust(adjust(states[3],y),y)
            if abs(states[4])==1 and (states[4]>0)==p:states[4]*=-1
            if abs(states[5])==3 and (states[5]>0)==p:states[5]//=3
print('same-counter events sharing a scored read tick',read_write,'additional same-tick events',multi_write,'execution sequence descents',execute_reorder)
ours=[(2,0,i,count-warm,wrong,early,tail,*v) for i,v in enumerate(scores)]
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'reference'
    subprocess.run(['c++','-std=c++17','-O2',here.parent/'replay.cc','-o',exe],check=True)
    out=subprocess.check_output([exe,str(warm)],input=raw).decode()
ref=[tuple(map(int,row.split(','))) for row in out.splitlines() if row.startswith('2,0,')]
assert ours==ref,(ours,ref)
print('delay,index,mode,scored,slow_wrong,early,tail,disagree,fast_wrong,slow_fixes,slow_harms')
for row in ours:print(*row,sep=',')
print('Matched all 66 fields across six modes.')
