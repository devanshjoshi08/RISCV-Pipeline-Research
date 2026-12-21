"""Validate raw epochs and compare the same dynamic branch across independent predictor runs."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,csv,itertools,statistics
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import read,report,groups
profiles=['pilot2','reserved2']
cells=['pip','key','base','both','mpp']
names=['small','large']+cells
write=sys.argv[1:]==['--write']
assert not sys.argv[1:] or write
evidence={n:read(d/(n+'.json.xz')) for n in names}
runs=[];mix=[];summary=[];decisions=[];comparisons=[]
for profile in profiles:
    base=list(csv.DictReader((d.parent/profile/'runs.csv').open()))
    aggregates=defaultdict(Counter)
    ratios=defaultdict(list)
    for r in base:
        w=r['window']
        group=w[2:]
        errors={};raw={}
        for n in names:
            run=evidence[n].pop(w)
            log=run['log']
            assert 'Read 2400000 instrs' in log and 'PIPELINE_FILL_LATENCY = 10' in log
            if n in cells and n!='mpp':
                assert 'TAGE_SIZE:1048813' in log and 'Perceptron size: 310110' in log and 'Arbiter size: 272' in log
                assert ('IDIOT size: 63022' in log)==(n in ['pip','key'])
            if n=='mpp':assert 'Perceptron size: 310110' in log and 'IDIOT size:' not in log
            if n=='large':assert 'TOTAL 1559831 bits' in log
            table=log.split('EPOCH       Instr')[1].splitlines()[1:8]
            stats=Counter()
            assert len(table)==7
            for j,line in enumerate(table):
                v=line.split()
                assert int(v[0])==j and int(v[1])==400000*(j<6)
                if j:stats.update(cycles=int(v[2]),conditional=int(v[4]),errors=int(v[5]),charge=int(v[10]))
                else:assert int(v[4])==int(r['warm_cond'])
            assert list(map(int,run['control'].split()))==[int(r['pieces']),int(r['conditional']),stats['errors'],stats['charge']]
            assert stats['conditional']==int(r['conditional'])
            if n=='small':
                assert r['sha256']==run['sha']
                assert [stats[k] for k in ['cycles','errors','charge']]==[int(r[k]) for k in ['cycles','errors','wrong_path']]
            err={}
            prev=400000
            for line in run['misses'].splitlines():
                i,pc,t,cost=map(int,line.split(','))
                assert prev<i<=2400000 and 0<t<=cost
                err[i]=(pc,t,cost)
                prev=i
            assert len(err)==stats['errors'] and sum(v[2] for v in err.values())==stats['charge']
            stats.update(late=sum(t>=32 for _,t,_ in err.values()),late_charge=sum(c for _,t,c in err.values() if t>=32))
            errors[n]=err
            raw[n]=stats
            runs.append(dict(profile=profile,window=w,policy=n,**stats,sha256=run['sha']))
            for g in [group,'total']:
                aggregates[g,n].update(stats)
                ratios[g,n].append(stats['cycles']/raw['small']['cycles'])
        for left,right in [('large','small'),('pip','large'),('key','pip'),('both','base'),('base','pip'),('both','key'),('both','large')]:
            q=Counter({k:raw[left][k]-raw[right][k] for k in ('cycles','errors','charge')})
            q.update(wins=raw[left]['cycles']<raw[right]['cycles'],ties=raw[left]['cycles']==raw[right]['cycles'])
            for g in [group,'total']:
                aggregates[g,left,right].update(q)
                ratios[g,left,right].append(raw[left]['cycles']/raw[right]['cycles'])
        for cell in cells:
            refs=['small','large',cell]
            shared=set.intersection(*(set(errors[n]) for n in refs))
            patterns=Counter()
            for i in set.union(*(set(errors[n]) for n in refs)):
                assert len({errors[n][i][0] for n in refs if i in errors[n]})==1
                patterns[sum((i in errors[k])<<j for j,k in enumerate(refs))]+=1
            assert patterns[7]==len(shared)
            for j,ref in enumerate(refs):
                err=errors[ref]
                assert len(err)==sum(patterns[m] for m in range(1,8) if m&(1<<j))
                s=Counter(errors=len(err),shared=len(shared),unique=patterns[1<<j],
                    shared_charge=sum(err[i][2] for i in shared),charge=raw[ref]['charge'],
                    late=raw[ref]['late'],late_charge=raw[ref]['late_charge'],
                    shared_late=sum(err[i][1]>=32 for i in shared),
                    shared_late_charge=sum(err[i][2] for i in shared if err[i][1]>=32))
                mix.append(dict(profile=profile,window=w,variant=cell,reference=ref,**s))
                for g in [group,'total']:aggregates[g,cell,ref,'joint'].update(s)
    for g in ['total']+groups:
        for ix,v in ratios.items():
            if ix[0]!=g:continue
            row=dict(profile=profile,group=g,policy=ix[1],**aggregates[ix],geomean_vs_control=round(statistics.geometric_mean(v),9))
            if len(ix)==2:summary.append(row)
            else:comparisons.append(dict(**row,control=ix[2]))
    for k in cells:
        for ref in ['small','large',k]:
            def get(g):return aggregates[g,k,ref,'joint']
            def passes(s):return s['late_charge']>0 and 5*s['shared_late_charge']>=3*s['late_charge']
            wins=sum(passes(get(g)) for g in groups)
            s=get('total')
            decisions.append(dict(profile=profile,variant=k,reference=ref,**s,groups=wins,passes=int(passes(s) and wins>=4)))
assert all(not x for x in evidence.values())
for file,items in [('runs',runs),('summary',summary),('pairs',comparisons),('overlap',mix),('decisions',decisions)]:
    report(d/(file+'.csv'),items,write)
for k in cells:print(k,'common late miss screen',all(r['passes'] for r in decisions if r['variant']==k))
