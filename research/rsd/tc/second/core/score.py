"""Validate the archived streams, then score each workload once. Use python3 without -O."""
from pathlib import Path
import math,tarfile,csv,sys,statistics,re
assert __debug__
here=Path(__file__).resolve().parent
inputs=list(csv.DictReader((here.parent/'inputs/manifest.csv').open()))
cohort={r['program']:{'tc/unseen':'recent11','tc/transfer':'transfer8'}.get(r['group'],'earlier26') for r in inputs}
programs=list(cohort)
fields='cycles first retired count cond errors targets redirects memory ordering branch'.split()
p12={'raw':(0,0,0),'long':(1,0,0),'joint':(1,0,1),'projection':(0,1,1)}
fixed=['identity','stride','code','shuffled']
def read(folder,name,modes,rotation=None):
    members={f'{p}_{m}.log':(p,m) for p in programs for m in modes}
    rows={}
    with tarfile.open(folder/(name+'.tar.xz'),'r|xz') as ar:
        for f in ar:
            p,m=members.pop(f.name)
            assert f.isfile() and f.size<150000000
            text=ar.extractfile(f).read()
            if rotation is not None:
                marker=f'ROTATION {rotation}\n'.encode()
                assert text.count(marker)==1
                text=text.replace(marker,b'')
            if m in p12:
                flags=p12[m]
                for header,i in zip(['TC_HISTORY W=64 K=56 P=12','TC_LOCAL cap=63','TC_SHORT W=32 K=24 P=12'],flags):
                    line,text=text.split(b'\n',1)
                    assert line.decode()==f'{header} enabled={i}'
            elif m in fixed:
                line,text=text.split(b'\n',1)
                assert line.decode()==f'FOLD {fixed.index(m)}'
                if m=='identity':
                    j=text.index(b'TC_CHECK ')
                    assert j>0 and text[:j].count(b'EVENT ')==text[:j].count(b'\n')
                    text=text[j:]
            elif m!='native':
                line,text=text.split(b'\n',1)
                assert line.decode()==f'ARM {m}'
            obs={k:int(n) for k,n in (s.split('=') for s in text.decode().splitlines()[-1].split()[1:])}
            assert list(obs)==fields and 0<obs['first']<=obs['cycles']
            ref=inputs[programs.index(p)]
            assert obs['retired']==obs['count']==int(ref['instructions']) and obs['cond']==int(ref['conditional'])
            assert text.startswith(('TC_CHECK retired={retired} cond={cond} errors={errors} done=1\n'.format(**obs)).encode())
            sites={}
            for line in text.decode().splitlines()[1:-1]:
                kind,*nums=line.split()
                pc,n,t,e,wrong=map(int,nums)
                assert kind=='SITE' and pc not in sites and 0<=t<=n and 0<=wrong<=t and 0<=e<=n-wrong
                sites[pc]=(n,t,e,wrong)
            for key,i in [('cond',0),('errors',2),('targets',3)]:
                assert sum(v[i] for v in sites.values())==obs[key]
            rows[p,m]=(obs,text,sites)
    assert not members
    return rows
def pct(xs):return 100*math.expm1(statistics.mean(xs))
def score(rows,contrasts,groups=None):
    for m,ctrl in contrasts:
        for group in groups or ['earlier26','recent11','transfer8','all45']:
            ps=[p for p in programs if cohort[p]==group or group=='all45']
            a,b=([rows[p,x][0] for p in ps] for x in [m,ctrl])
            dl=[math.log(x['cycles']/y['cycles']) for x,y in zip(a,b)]
            adj=[math.log((x['cycles']-x['first']+1)/(y['cycles']-y['first']+1)) for x,y in zip(a,b)]
            leave=[pct(dl[:i]+dl[i+1:]) for i in range(len(dl))]
            worst,best=max(dl),min(dl)
            diff={k:sum(x[k]-y[k] for x,y in zip(a,b)) for k in fields[5:]}
            mpki=statistics.mean(1000*(x['errors']-y['errors'])/x['retired'] for x,y in zip(a,b))
            site=[v[2]-rows[p,ctrl][2][pc][2] for p in ps for pc,v in rows[p,m][2].items()]
            yield dict(mode=m,base=ctrl,group=group,cycles=pct(dl),wins=sum(t<0 for t in dl),ties=dl.count(0),losses=sum(t>0 for t in dl),
                 median=statistics.median(100*math.expm1(t) for t in dl),loo_min=min(leave),loo_max=max(leave),exclude_startup=pct(adj),
                 best=ps[dl.index(best)],best_delta=pct([best]),worst=ps[dl.index(worst)],worst_delta=pct([worst]),
                 delta_mpki=mpki,**diff,sites_better=sum(t<0 for t in site),sites_worse=sum(t>0 for t in site),
                 gross_saved=-sum(min(0,t) for t in site),gross_added=sum(max(0,t) for t in site))
def emit(table):
    for i,r in enumerate(table):
        if not i:
            w=csv.DictWriter(sys.stdout,list(r),lineterminator='\n')
            w.writeheader()
        w.writerow({k:round(v,7) if type(v)==float else v for k,v in r.items()})
def validate(rows):
    for (p,m),(obs,text,sites) in rows.items():
        if m in ('identity','raw'):assert text==rows[p,'native'][1],(p,m)
        assert {pc:v[:2] for pc,v in sites.items()}=={pc:v[:2] for pc,v in rows[p,'native'][2].items()}
def report(data,modes,contrasts,arg,groups=None):
    validate(data)
    if arg=='results':
        emit(dict(program=p,group=cohort[p],mode=m,**data[p,m][0]) for p in programs for m in modes)
    elif arg=='summary':emit(score(data,contrasts,groups))
    else:raise ValueError(arg)
if __name__=='__main__':
    data=read(here,'native',['native'])
    data.update(read(here,'sim',p12))
    modes=list(p12)
    pairs=[(x,y) for i,x in enumerate(modes) for y in modes[:i]]
    if sys.argv[1]=='fold':
        data.update(read(here.parent/'fold','fold',fixed))
        modes=fixed
        pairs=[(x,'raw') for x in fixed[1:]]+[('code','shuffled'),('code','stride'),('code','joint'),('stride','joint')]
    else:assert sys.argv[1]=='core'
    report(data,modes,pairs,sys.argv[2])
