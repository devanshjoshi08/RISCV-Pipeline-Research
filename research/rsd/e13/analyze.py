"""Describe within-image causal contrasts. No individual benchmark is weighted by run length."""
import argparse,csv,itertools,statistics
from pathlib import Path
if not __debug__:raise ValueError('Enable checks')
ap=argparse.ArgumentParser()
ap.add_argument('data',type=Path,help='Directory with GROUP/summary.csv')
ap.add_argument('out',type=Path)
ap.add_argument('groups',nargs='*',default=['extra','old','sort'])
args=ap.parse_args()
args.out.mkdir(exist_ok=True,parents=True)
def table(name,records):
    with (args.out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
def mean(ratios):
    return (statistics.geometric_mean(ratios)-1)*100
def pct(ratio):
    return (ratio-1)*100
def margin(x):
    return f'{x:+.5f}'
def tally(ratios):
    return f'{sum(r<1 for r in ratios)}/{ratios.count(1)}/{sum(r>1 for r in ratios)}'
def score(x):
    return 1 if x>0 else -1 if x<0 else 0

policies=('native','selective','sweep','empty','commit','wait','loadtag','pair','pairgate')
predictors=('pc','g6','g10','tagged')
branches=[('g6','g10'),('tagged','g10'),('pc','g10')]
raw={}
programs={}
for g in args.groups:
    with (args.data/g/'summary.csv').open() as f:
        rows=list(csv.DictReader(f))
    names=list(dict.fromkeys(r['program'] for r in rows))
    assert len(names)==dict(extra=6,old=5,sort=1)[g]
    programs[g]=names
    for r in rows:
        k=r['program'],r['predictor'],r['memory']
        assert r['group']==g and k not in raw and k[1] in predictors and k[2] in policies
        raw[k]=r
    assert len(rows)==len(names)*36
def cycles(p,h,m):
    return int(raw[p,h,m]['cycles'])
gaps=[]
effects=[]
ranks=[]
def paired(p,h):
    return [(m,pct(cycles(p,h,m)/cycles(p,'g10',m))) for m in policies]
for g,names in programs.items():
    for p in names:
        assert len({(raw[p,h,m]['sha256'],raw[p,h,m]['instructions']) for h,m in itertools.product(predictors,policies)})==1
        for m in policies:
            c={h:cycles(p,h,m) for h in predictors}
            base_best=min(cycles(p,h,'native') for h in predictors)
            winner=[h for h in predictors if c[h]==min(c.values())]
            baseline=[h for h in predictors if cycles(p,h,'native')==base_best]
            ranks.append(dict(group=g,program=p,memory=m,**c,fastest='/'.join(winner),native_fastest='/'.join(baseline),
                cost_native_choice_pct=margin(pct(min(c[h] for h in baseline)/min(c.values())))))
            for a,b in branches:
                x=pct(cycles(p,a,'native')/cycles(p,b,'native'))
                y=pct(c[a]/c[b])
                flip=score(x)*score(y)==-1
                gaps.append(dict(group=g,program=p,compare=a+' vs '+b,memory=m,native_gap_pct=margin(x),
                    gap_pct=margin(y),difference_pp=margin(y-x),flip=int(flip),both_one_percent=int(flip and min(abs(x),abs(y))>=1)))
        for h in predictors:
            for test,base in [('selective','native'),('commit','native'),('sweep','native'),('loadtag','native'),('wait','native'),('empty','native'),('pair','native'),('pair','loadtag'),('pairgate','pair')]:
                a,b=(raw[p,h,m] for m in (test,base))
                effects.append(dict(group=g,program=p,predictor=h,test=test,control=base,
                    cycles_delta=int(a['cycles'])-int(b['cycles']),pct=margin(pct(int(a['cycles'])/int(b['cycles']))),
                    recoveries_delta=int(a['memory_recoveries'])-int(b['memory_recoveries']),edges_delta=int(a['edges'])-int(b['edges'])))
    print('GROUP',g,*names)
    print('Memory mode, fastest by program, worst cost of carrying native winner over, sign reversals / both >=1%, largest absolute gap change (pp)')
    for m in policies:
        rr=[x for x in ranks if x['memory']==m and x['group']==g]
        result=[]
        for a,b in branches:
            gg=[x for x in gaps if x['memory']==m and x['group']==g and x['compare']==a+' vs '+b]
            result.append('%s:%d/%d %.4f'%(a,sum(v['flip'] for v in gg),sum(v['both_one_percent'] for v in gg),max(abs(float(v['difference_pp'])) for v in gg)))
        print(m,*(r['fastest'] for r in rr),max(float(r['cost_native_choice_pct']) for r in rr),*result)
    print('Within-predictor cycle changes (geomean %, wins/ties/losses, >=1% wins, best, worst)')
    for test,base in dict.fromkeys((x['test'],x['control']) for x in effects):
        for h in predictors:
            ratios=[cycles(p,h,test)/cycles(p,h,base) for p in names]
            print(test,'vs',base,h,margin(mean(ratios)),tally(ratios),sum(x<=0.99 for x in ratios),
                  margin(pct(min(ratios))),margin(pct(max(ratios))))
    print('Direction comparisons (geomean % vs g10 and wins/ties/losses)')
    for m in policies:
        print(m,*(f'{h} {margin(mean(rs))} {tally(rs)}' for h,b in branches
                for rs in [[cycles(p,h,m)/cycles(p,b,m) for p in names]]))
table('ranking.csv',ranks)
table('gaps.csv',gaps)
table('effects.csv',effects)

# Post hoc sensitivity. Use the smaller percentage change across the two
# denominator conventions so the test is independent of predictor order.
pairwise=[]
for g,names in programs.items():
    for p in names:
        for a,b in itertools.combinations(predictors,2):
            def gap(m):
                x,y=cycles(p,a,m),cycles(p,b,m)
                return 100*(x-y)/max(x,y)
            x=gap('native')
            for m in policies[1:]:
                y=gap(m)
                reversal=score(x)*score(y)==-1
                pairwise.append(dict(group=g,program=p,first=a,second=b,memory=m,
                    native_pct=margin(x),alternate_pct=margin(y),reversal=int(reversal),
                    strong=int(reversal and min(abs(x),abs(y))>=1)))
    print('All six unordered pairs vs native for',g)
    for m in policies[1:]:
        rs=[v for v in pairwise if v['memory']==m and v['group']==g]
        print(m,'contrasts',len(rs),'flips',sum(v['reversal'] for v in rs),
              'flips with both margins >=1%',sum(v['strong'] for v in rs))
table('pairwise.csv',pairwise)
