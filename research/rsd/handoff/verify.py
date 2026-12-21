"""Run inside an extracted partner kit. Python 3 only, no simulator or network."""
from pathlib import Path
import csv, hashlib, math, subprocess, sys
if not __debug__:
    raise RuntimeError("Enable Python assertions")
here=Path(__file__).resolve().parent
root=here/'Evidence/files'
items=(here/'SHA256SUMS').read_text().splitlines()
for entry in items:
    h,name=entry.split('  ',1)
    assert hashlib.sha256((here/name).read_bytes()).hexdigest()==h,name
print('Verified',len(items),'file digests',flush=True)
def rows(file,**keys):
    with (root/file).open(encoding='utf-8',newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in keys.items())]
def row(file,**keys):
    r,=rows(file,**keys)
    return r
def percent(x,y):
    return 100*(x/y-1)
def ck(x,y):
    assert abs(x-y)<0.000001,(x,y)
r={s['id']:int(s['cycles']) for s in rows('experiments/E6/summary.csv')}
diff=[r['sort_6_'+a]-r['sort_10_'+b] for a,b in [('early','late'),('early','early'),('late','late')]]
assert diff==[96106,-43966,-36827]
m='tc/admission/memory/'
a={r['policy']:r for r in rows(m+'intervention.csv',model='ct')}
for s in rows(m+'intervention.csv'):
    ck(percent(int(s['p12_cycles']),int(s['raw_cycles'])),float(s['cycle_pct']))
assert int(a['native']['raw_errors'])-int(a['native']['p12_errors'])==3346
assert [int(a[k]['cycle_difference']) for k in ['native','suppress','inject','placebo']]==[11417,-51469,-49292,11417]
assert [int(a['inject'][k])-int(a['suppress'][k]) for k in ['raw_cycles','p12_cycles']]==[60437,62614]
obs=rows(m+'trigger/observations.csv')
assert sorted(int(s['load_minus_store']) for s in obs)==[-3,0,4,22]
assert all((int(s['store_ordinal']),int(s['load_ordinal']))==(536518,536554) for s in obs)
ss=rows(m+'single/effects.csv')
assert len(ss)==9 and sorted(s['program'] for s in ss if '1' in (s['suppress_sign_flip'],s['inject_sign_flip']))==['jsmn','picohttp']
print('E1-E2   Sort gaps',diff,'GSM native / block / inject',*[a[k]['cycle_pct'] for k in ['native','suppress','inject']])
for group,n in [('old45',45),('new9',9),('eight',8),('long',6)]:
    d={mode:{s['program']:s for s in rows('tc/cross/window/results.csv',mode=mode,group=group)} for mode in ['exit','repeat']}
    assert len(d['exit'])==n and d['exit'].keys()==d['repeat'].keys()
    ratios=[int(d['repeat'][p]['cycles'])/int(d['exit'][p]['cycles']) for p in d['exit']]
    mean=math.exp(sum(map(math.log,ratios))/n)
    report=row('tc/cross/window/summary.csv',group=group,base='exit',mode='repeat')
    ck(percent(mean,1),float(report['cycles']))
    if group=='long':
        ck(percent(1,mean),0.047371)
        saved={p:int(d['exit'][p]['errors'])-int(d['repeat'][p]['errors']) for p in d['exit']}
        assert sum(saved.values())==421 and saved['smaz']+saved['quadsort']==417
    print('E5     ',group,round(percent(mean,1),6),'percent cycles')
assert row('tc/run/summary.csv',cohort='new',candidate='ct38',reference='ct30')['losses']=='10'
assert len(rows('tc/survival/directory_totals.csv'))==15 and all(int(s['added'])>0 for s in rows('tc/survival/directory_totals.csv'))
for script in ['chains/equal/check.py','rejoin/fetch/check.py']:
    print('Reconstructing from logged observations',script,flush=True)
    subprocess.run([sys.executable,'-B',str(root/script)],check=True)
oracle=row('chains/equal/summary.csv',calendar='remapped',group='all')
assert (int(oracle['cost_cycles'])-int(oracle['count_cycles']),int(oracle['cost_misses'])-int(oracle['count_misses']))==(-46000,591)
live={p:sum(int(s['cycles']) for s in rows('horizon/steering/runs.csv',policy=p)) for p in ['net','weighted','full']}
assert live['weighted']-live['net']==11258 and live['full']==7993646
for prof,delta,savings in [('pilot2',3956,8201),('reserved2',-3586,273)]:
    tab={s['policy']:int(s['cycles']) for s in rows('chains/modern/summary.csv',profile=prof,group='total')}
    timing=row('chains/modern/timing.csv',profile=prof,group='total')
    assert int(timing['ex_cycles'])==tab['both']
    assert int(timing['ret_cycles'])-tab['both']==delta
    assert tab['pip']-tab['key']==(28327 if prof=='pilot2' else 20450)
    caps={s['cap']:int(s['cycles']) for s in rows('chains/records/live_summary.csv',profile=prof,group='total')}
    assert caps['53']-caps['0']==savings
    share=row('chains/modern/decisions.csv',profile=prof,variant='both',reference='small')
    print('E8-E9  ',prof,'correctly paired delta',delta,'capacity savings',savings,'shared charge %',round(100*int(share['shared_late_charge'])/int(share['late_charge']),1))
f='rejoin/fetch/programs.csv'
assert len(rows(f))==68
for omitted,credit,cycles in [(None,27017,31108619),('fannkuch',21295,30662015)]:
    pool=[s for s in rows(f) if s['program']!=omitted]
    assert sum(int(s['credit']) for s in pool)==credit and sum(int(s['cycles']) for s in pool)==cycles
    print('E12    ',len(pool),'programs',round(100*credit/cycles,6),'percent local credit')
for name,match,distinct in [('smaz',166095,129331),('quadsort',48286,45755),('tinyregex',1879,1851)]:
    r=row('rejoin/audit/summary.csv',program=name,kind='op',min_lead=1,horizon=32)
    assert int(r['matched'])==match and int(r['distinct_first'])==distinct
h='handoff/historical/'
custom=rows(h+'sgf_factorial_ablation.csv')
assert len(custom)==120
for stage,full,alone,slow in [('6',1.757,.127,3),('7',1.682,.231,3),('8',1.533,.198,4)]:
    runs=[s for s in custom if s['stage']==stage]
    names=sorted({s['benchmark'] for s in runs})
    assert len(names)==10
    times={}
    for n in names:
        cohort=[s for s in runs if s['benchmark']==n]
        times[n]={s['variant']:int(s['cycles']) for s in cohort}
        assert set(times[n])==set('ABCD')
        for field in ['retired_instructions','conditional_branches','checksum']:
            assert len({s[field] for s in cohort})==1
    for mode,expect in [('A',full),('B',alone)]:
        gain=percent(math.exp(sum(math.log(t[mode]/t['D']) for t in times.values())/10),1)
        assert round(gain,3)==expect,(stage,mode,gain)
    assert sum(t['B']<t['D'] for t in times.values())==slow
cross=rows(h+'simulator_crosscheck.csv')
assert len(cross)==48
assert sorted(tuple(x.values())[1:] for x in cross if x['simulator']=='icarus')==sorted(tuple(x.values())[1:] for x in cross if x['simulator']=='verilator')
cv=rows(h+'cva6_full_results.csv')
assert len(cv)==20 and all(s['architectural_match']=='yes' for s in cv)
assert [sum(int(s['mispredictions']) for s in cv if s['configuration'][0]==p) for p in 'BC']==[546031,567724]
rates=[float(s['sgf_speedup_over_baseline']) for s in cv if s['configuration'][0]=='C']
assert len(rates)==10 and round(math.exp(sum(map(math.log,rates))/10),5)==.99873
assert (root/h/'late-fault.txt').read_text().count('branch_retired=0 ghr_update_before_kill=1')==2
print('E15     Stage comparisons, simulator matches, CVA6 speed ratio and two fault markers confirmed.')
print('All selected comparisons passed. No processor simulation was run.')
