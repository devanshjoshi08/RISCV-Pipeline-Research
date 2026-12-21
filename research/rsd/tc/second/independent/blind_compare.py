"""Compare the two scorings only after independent regeneration. Print primary site strata."""
from collections import Counter
from blind import HERE, MODES, PACKS, FROZEN, read


def unique(path,*fields):
    rows=read(path)
    mapping={tuple(r[f] for f in fields):r for r in rows}
    assert len(mapping)==len(rows)
    return mapping


def close(value,s):
    assert abs(value-float(s))<1.1e-7,(value,s)


main=HERE.parent/'blind'
arms=unique(HERE/'blind_arms.csv','program','mode')
pairs=unique(HERE/'blind_pairs.csv','candidate','base')
sites=unique(HERE/'blind_sites.csv','program','pc')
context=unique(HERE/'blind_context.csv','program','pc')
programs=[p for p in FROZEN if (p,'native') in arms]
assert set(arms)=={(p,m) for p in programs for m in MODES}
for table,modes in [('results',MODES[1:]),('counts',PACKS['guard']+PACKS['qloop'])]:
    raw=unique(main/(table+'.csv'),'program','mode')
    assert set(raw)=={(p,m) for p in programs for m in modes}
    for k,r in raw.items():
        for f,v in r.items():
            if f=='group':
                assert v=='confirmation'
            elif f in ('duff','cover','gsm'):
                assert not v
            else:
                assert arms[k]['fifo_drops' if f=='drops' else f]==v,(k,f,v)
    print('Verified',len(raw),table,'rows')
fields={'cycles':'change_pct','wins':'lower','ties':'equal','losses':'higher','median':'median_pct',
        'loo_min':'min1','loo_max':'max1','exclude_startup':'no_startup_pct',
        'sites_better':'lower_sites','sites_worse':'higher_sites','gross_saved':'gross_saved',
        'gross_added':'gross_added'}
fields.update({k:'delta_'+k for k in ('errors','targets','redirects','memory','ordering','branch')})
summary=unique(main/'summary.csv','mode','base')
for (m,b),r in summary.items():
    q=pairs[m,b]
    assert r['group']=='confirmation'
    for k,f in fields.items():
        close(float(q[f]),r[k])
    mpki=0
    changes={}
    for p in programs:
        x,y=arms[p,m],arms[p,b]
        mpki+=1000*(int(x['errors'])-int(y['errors']))/int(x['retired'])
        changes[p]=100*(int(x['cycles'])/int(y['cycles'])-1)
    close(mpki/len(programs),r['delta_mpki'])
    for label,choose in [('best',min),('worst',max)]:
        assert changes[r[label]]==choose(changes.values())
        close(changes[r[label]],r[label+'_delta'])
print('Verified',len(summary),'common comparisons')
assert sites.keys()==context.keys()
groups=Counter()
for k,r in sites.items():
    c=context[k]
    assert (r['count'],r['taken'])==(c['n'],c['taken'])
    assert int(c['kernel32'])<=int(c['kernel'])<=int(c['n'])
    assert 0<=int(c['kernel63'])<=int(c['kernel32'])<=int(c['period32'])
    assert int(c['cap63'])<=int(c['period33'])<=int(c['period32'])<=int(c['n'])
    change=int(r['primary_change'])
    assert change==int(r['literalL'])-int(r['both'])
    for label in ('period32' if int(c['period32']) else 'absent',
                  'kernel' if c['kernel']==c['n'] else 'mixed' if int(c['kernel']) else 'outside'):
        groups[label,'sites']+=1
        groups[label,'changed']+=int(change!=0)
        groups[label,'saved']+=max(0,-change)
        groups[label,'added']+=max(0,change)
        groups[label,'net']+=change
for label in sorted({g for g,k in groups}):
    print(label,*[f'{k}={groups[label,k]}' for k in ('sites','changed','saved','added','net')])
