"""Paired policy effects and conditional-history effects. Positive means extra cycles."""
import argparse
import statistics
from smoke import HERE, TC, GRID, read
from verify_memory import table, GROUPS, EXPECTED, original, verify

POLICIES=('native','rotate','confirm')
SETS=original.sets
COHORTS={
    'development':SETS['dev']+SETS['eight'],
    'eleven':SETS['new'],
    'eight':SETS['transfer'],
    'eight_omit_gsm':[p for p in SETS['transfer'] if p!='gsm_dec'],
    'all':[p for g in GROUPS for p in SETS[g]],
    'all_omit_gsm':[p for g in GROUPS for p in SETS[g] if p!='gsm_dec'],
}

def pct(x):
    return f'{(x-1)*100:+.6f}'

def ratio(a,b,k='cycles'):
    for name in ('program','instructions','conditional','sha256'):
        assert a[name]==b[name]
    return int(b[k])/int(a[k])

def compare(cohort,contrast,arm,pairs,reference=None):
    def delta(k):
        return sum(int(b[k])-int(a[k]) for a,b in pairs.values())
    vals={p:ratio(a,b) for p,(a,b) in pairs.items()}
    ratios=list(vals.values())
    omit={p:statistics.geometric_mean(x for name,x in vals.items() if name!=p) for p in vals}
    best=min(vals,key=vals.get)
    worst=max(vals,key=vals.get)
    lo=min(omit,key=omit.get)
    hi=max(omit,key=omit.get)
    rev=''
    if reference is not None:
        rev=sum((r-1)*(ratio(*reference[p])-1)<0 for p,r in vals.items())
    return dict(cohort=cohort,contrast=contrast,arm=arm,n=len(vals),
                cycle_pct=pct(statistics.geometric_mean(ratios)),
                median_pct=pct(statistics.median(ratios)),
                wins=sum(x<1 for x in ratios),ties=ratios.count(1),losses=sum(x>1 for x in ratios),
                delta_cycles=delta('cycles'),delta_direction_misses=delta('direction_miss'),
                delta_memory_recoveries=delta('memory_recoveries'),best=best,best_pct=pct(vals[best]),
                worst=worst,worst_pct=pct(vals[worst]),omit_min=lo,omit_min_pct=pct(omit[lo]),
                omit_max=hi,omit_max_pct=pct(omit[hi]),reversals_vs_native=rev)

def aggregate(rows):
    for cohort,names in COHORTS.items():
        for base in ('native','rotate'):
            for arm in GRID:
                pairs={p:(rows[base,p+'_'+arm],rows['confirm',p+'_'+arm]) for p in names}
                yield compare(cohort,'confirm_vs_'+base,arm,pairs)
        for model in ('ct','cl'):
            native=None
            for policy in POLICIES:
                pairs={p:(rows[policy,p+'_'+model+'30'],rows[policy,p+'_'+model+'38']) for p in names}
                yield compare(cohort,'p12_vs_raw_'+policy,model,pairs,native)
                if policy=='native': native=pairs

def effects(rows):
    decisions={r['job']:r for r in read(HERE/'decisions.csv') if r['policy']=='confirm'}
    assert set(decisions)==set(EXPECTED)
    for job in EXPECTED:
        a,b,c=(rows[k,job] for k in POLICIES)
        events=decisions[job]
        yield dict(program=c['program'],arm=c['model']+c['mode'],
                   native=a['cycles'],rotate=b['cycles'],confirm=c['cycles'],
                   confirm_vs_native_pct=pct(ratio(a,c)),confirm_vs_rotate_pct=pct(ratio(b,c)),
                   confirm_minus_native_cycles=int(c['cycles'])-int(a['cycles']),
                   confirm_minus_native_errors=int(c['direction_miss'])-int(a['direction_miss']),
                   confirm_minus_native_recoveries=int(c['memory_recoveries'])-int(a['memory_recoveries']),
                   requests=events['requests'],admitted_writes=events['writes'],
                   distinct_indices=events['requested_indices'],distinct_admitted=events['written_indices'])

def changes(rows):
    for p in COHORTS['all']:
        for model in ('ct','cl'):
            values={}
            for policy in POLICIES:
                a,b=[rows[policy,p+'_'+model+mode] for mode in ('30','38')]
                values[policy]=int(b['cycles'])-int(a['cycles'])
            if any(values['native']*values[k]<0 for k in ('rotate','confirm')):
                yield dict(program=p,model=model,**values,
                           rotate_reversal=int(values['native']*values['rotate']<0),
                           confirm_reversal=int(values['native']*values['confirm']<0))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true',help='Create new score tables once')
    save=parser.parse_args().record
    data=read(HERE/'results.csv')
    rows={(r['policy'],verify.key(r)):r for r in data}
    assert len(rows)==len(data)==540
    assert set(rows)=={(k,j) for k in POLICIES for j in EXPECTED}
    scores=list(aggregate(rows))
    table(HERE/'scores.csv',scores,save)
    table(HERE/'effects.csv',list(effects(rows)),save)
    table(HERE/'reversals.csv',list(changes(rows)),save)
    for r in scores:
        if r['cohort']=='all':
            print(r['contrast'],r['arm'],r['cycle_pct'],r['wins'],r['ties'],r['losses'])

if __name__=='__main__': main()
