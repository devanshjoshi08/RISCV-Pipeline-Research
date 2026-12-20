"""Reconstruct all table lookups and distinguish counterfactuals on fixed schedules."""
import csv,sys,struct
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
if not __debug__:raise ValueError('checks required')
out,root=map(Path,sys.argv[1:3])
out.mkdir()
def step(v,y):return min(v+1,3) if y else max(v-1,0)
def measure(path,forced):
    log=(path/'sim.log').read_text().splitlines()
    retired=[tuple(map(int,x.split()[1:])) for x in log if x.startswith('B19 ')]
    trained=[tuple(map(int,x.split()[1:])) for x in log if x.startswith('T19 ')]
    seq=list(struct.iter_unpack('<IIB',(root/'trace0'/(path.name+'.br')).read_bytes()))
    by={x[0]:x for x in retired}
    assert len(by)==len(seq)==len(retired)
    assert all((r[2],r[6])==(a,y) for r,(a,_,y) in zip(retired,seq))
    lookups=sorted((k,pc,h,pair,y) for clk,k,pc,h,pair,y,l,g,s in trained)
    assert len(set(v[0] for v in lookups))==len(lookups)
    assert by.keys()<={x[0] for x in lookups}
    l=[2]*512;g=[2]*1024;c=[1]*512
    right=[2]*1024;identity=defaultdict(lambda:2)
    lastPC=[None]*1024; lastKey=[None]*1024
    ins={}; service=set()
    cursor=0
    stats=Counter(); ages=[]; results={}
    for clock,key,pc,h,pair,y,lv,gv,cv in trained:
        assert key//2<clock
        while cursor<len(lookups) and lookups[cursor][0]//2<=clock:
            k,p,his,directions,tk=lookups[cursor]
            cursor+=1
            ix=(p>>2)&511
            ig=((p>>2)&1023)^his
            lp=l[ix]>=2;gp=g[ig]>=2
            assert lp+2*gp==directions,(path,k,lp,gp,directions)
            ins[k]=g[ig]
            if k not in by:continue
            _,meta,a,gh,pair2,pred,act,bad=by[k]
            assert (p,his,directions,tk)==(a,gh,pair2,act)
            hit=meta>>2;isCond=meta>>1&1;chooser=meta&1
            assert chooser==int(c[ix]>=2)
            def apply(val):return int(hit and (not isCond or val))
            assert apply(gp if forced or chooser else lp)==pred
            results[k]=(p,his,pred,act,apply(gp),hit)
            for tag,v in [('btb_miss',not hit),('btb_miss_taken',not hit and tk),('pc_error',apply(lp)!=tk),
                          ('global_error',apply(gp)!=tk),('miss',pred!=tk),('global_retired_only',apply(right[ig]>=2)!=tk),
                          ('global_private',apply(identity[p,his]>=2)!=tk),('last_other',lastPC[ig] not in (None,p)),
                          ('last_squashed',lastKey[ig] is not None and lastKey[ig] not in by),
                          ('last_other_global_err',lastPC[ig] not in (None,p) and apply(gp)!=tk)]:
                stats[tag]+=v
        i=(pc>>2)&511;j=(pc>>2&1023)^h
        assert (l[i],g[j],c[i])==(lv,gv,cv)
        assert key in ins and key not in service
        service.add(key)
        ages.append(clock-key//2)
        stats['squashed']+=key not in by
        if key in by:
            right[j]=step(right[j],y)
        identity[pc,h]=step(identity[pc,h],y)
        if pair in (1,2):
            stale=pair!=((lv>=2)+2*(gv>=2))
            stats['votes']+=1
            stats['stale']+=stale
            stats['squashed_votes']+=key not in by
            c[i]=step(cv,(pair>>1)==y)
        l[i]=step(lv,y);g[j]=step(gv,y)
        lastPC[j]=pc;lastKey[j]=key
    assert len(results)==len(seq)
    stats['mean_delay']=round(mean(ages),3)
    stats['count']=len(seq)
    assert stats['miss']==int(next(line for line in log if line.startswith('RETIRE_STATS')).split()[2])
    return [results[r[0]] for r in retired],stats
def table(name,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
stats=[];diffs=[]
for p in sorted(d.name for d in (root/'hybrid').iterdir()):
    a,s=measure(root/'hybrid'/p,False)
    b,t=measure(root/'global'/p,True)
    stats.extend([dict(program=p,mode='hybrid',**s),dict(program=p,mode='global',**t)])
    rec=Counter()
    for (pc,h,pred,y,g,hit),(pc2,h2,pred2,y2,g2,hit2) in zip(a,b,strict=True):
        assert pc==pc2 and y==y2 and pred2==g2
        rec['different_history']+=h!=h2
        rec['different_btb']+=hit!=hit2
        rec['direct']+=int(pred!=y)-int(g!=y)
        rec['other_history']+=(h!=h2)*(int(g!=y)-int(g2!=y))
        rec['same_history']+=(h==h2)*(int(g!=y)-int(g2!=y))
    assert rec['direct']+rec['other_history']+rec['same_history']==s['miss']-t['miss']
    print(p,dict(rec),flush=True)
    diffs.append(dict(program=p,**rec))
table('streams.csv',stats);table('differences.csv',diffs)
