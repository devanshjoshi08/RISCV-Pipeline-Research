"""Validate inputs, check archived controls and summarize all fixed schedule comparisons."""
from pathlib import Path
import csv
import hashlib
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCHEDULES = ['1-3-10-30','2-5-12-30','4-8-15-30','6-10-18-30',
             '2-6-20-64','4-10-25-64','2-5-12-64']
DEFAULT = SCHEDULES[1]
COHORTS = {'rvdev':18, 'cbp':6, 'rvnew':8, 'spec':20}
CONFIGS = [(s,h,m,d) for s in SCHEDULES
           for h in (['raw'] if s.endswith('-64') else ['raw','phase','noage'])
           for m in ['tage','small','loop'] for d in [0,16]]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w', newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def verify_inputs(source, work):
    expected = {g:{} for g in COHORTS}
    audit=[]
    def add(g,p,folder,inst,warm,n,nwarm,sha):
        assert p not in expected[g] and n>nwarm and inst>warm
        stream=(folder/(p+'.br')).read_bytes()
        assert len(stream)==n*9 and hashlib.sha256(stream).hexdigest()==sha, p
        expected[g][p]=inst-warm,n-nwarm
        audit.append(dict(cohort=g,program=p,instructions=inst,warmup=warm,
                          branches=n,warmup_branches=nwarm,br_sha256=sha))
    for folder,fn,g in [(source/'trace0',ROOT/'e18/trace0.log','rvdev'),
                        (source/'exttrace',ROOT/'e22/exttrace.log','rvdev'),
                        (work/'new',work/'trace.log','rvnew')]:
        for line in fn.read_text().splitlines():
            p,inst,n,sha=line.split()
            add(g,p,folder,int(inst),0,int(n),0,sha)
    for f in ['e12/branch_reference.csv','e12/branch_holdout.csv','extended/branches.csv','unseen/branches.csv']:
        g='rvnew' if f.startswith('unseen/') else 'rvdev'
        for r in read(ROOT/f):
            assert expected[g][r['program']]==(int(r['instructions']),int(r['conditional']))
    for r in read(ROOT/'external/reader.csv'):
        g=r['group']
        if g.startswith('sample_'):continue
        assert int(r['instructions'])==2400000
        add('cbp',g,source/'cbp-traces',2400000,400000,int(r['conditional']),
            int(r['warmup_conditional']),r['br_sha256'])
    for r in read(ROOT/'champ/manifest.csv'):
        assert int(r['collisions'])==0
        add('spec',r['program'],source/'specbranches',3000000,500000,
            int(r['conditionals']),int(r['warmup']),r['br_sha256'])
    assert {g:len(x) for g,x in expected.items()}==COHORTS
    write(work/'inputs.csv',audit)
    return expected


def check_baselines(groups):
    # Reproduce prior full TAGE results and the independent E22 ideal loop model.
    enc={'0':'raw','1':'phase','3':'noage'}
    checked=0
    for g,fn in [('rvdev','e23/rv23.csv'),('cbp','e23/cbp23.csv'),('spec','champ/results.csv')]:
        for r in read(ROOT/fn):
            if g!='spec' and (r['w']!='30' or r['k']!='22' or
                r['p']!=('1' if r['mode']=='0' else '2') or r['mode'] not in enc): continue
            row=groups[g][DEFAULT,enc[r['mode']],'tage',int(r['delay'])][r['program']]
            assert row['misses']==int(r['misses']) and row['branches']==int(r.get('n',r.get('conditional')))
            assert row['changed_key']==int(r['changed'])
            checked+=1
    assert checked==(18+6+20)*3*2
    loopchecks=0
    for fn in ['devtrace','testtrace','external']:
        g='cbp' if fn=='external' else 'rvdev'
        for r in read(ROOT/('e22/'+fn+'.csv')):
            if r['model']!='cl' or r['mode']!='30': continue
            row=groups[g][DEFAULT,'raw','loop',int(r['delay'])][r['program']]
            assert [row[f] for f in ['misses','branches','loop_used','loop_saved','loop_cost']]==[
                int(r[f]) for f in ['misses','count','loop_predictions','saved','lost']]
            loopchecks+=1
    assert loopchecks==(18+6)*2
    print(f'{checked} E23 and {loopchecks} E22 loop reference rows matched')


def allocator(work, groups, expected):
    raw=[]; summary=[]
    for g,ns in expected.items():
        modes={(name,i):{} for name in ['allocation','conditional'] for i in [0,64,128,192]}
        for r in read(work/('allocator-'+g+'.csv')):
            p=r['program']
            inst,n=ns[p]
            key=r['advance_on'],int(r['offset'])
            assert p not in modes[key] and int(r['branches'])==n
            if key==('allocation',0):
                x=groups[g][DEFAULT,'phase','tage',0][p]
                for f in ['branches','changed_key','corrected','regressed','corrected_changed','regressed_changed']:
                    assert int(r[f])==x[f]
                assert int(r['phase_misses'])==x['misses']
                assert int(r['raw_misses'])==groups[g][DEFAULT,'raw','tage',0][p]['misses']
            delta=(int(r['phase_misses'])-int(r['raw_misses']))*1000/inst
            modes[key][p]=delta
            raw.append(dict(cohort=g,instructions=inst,**r,delta_mpki=round(delta,6)))
        for (how,off),rows in modes.items():
            assert ns.keys()==rows.keys()
            ds=list(rows.values())
            summary.append(dict(cohort=g,advance_on=how,offset=off,mean_delta_mpki=round(mean(ds),6),
                                median_delta_mpki=round(median(ds),6),omit_best=round(mean(sorted(ds)[1:]),6),
                                wins=sum(d<0 for d in ds),ties=ds.count(0),losses=sum(d>0 for d in ds)))
    write(work/'allocator.csv',raw)
    write(work/'allocator-summary.csv',summary)


def assess(source,work):
    expected=verify_inputs(source,work)
    allrows=[];groups={};summary=[];primary=[]
    for g,ns in expected.items():
        data=groups[g]={cfg:{} for cfg in CONFIGS}
        for row in read(work/(g+'.csv')):
            p=row['program'];cfg=row['schedule'],row['encoding'],row['model'],int(row['delay'])
            assert p not in data[cfg]
            r={k:int(v) for k,v in list(row.items())[5:]}
            assert r['branches']==ns[p][1]
            data[cfg][p]=r
            allrows.append(dict(cohort=g,instructions=ns[p][0],**row))
        def mpki(r,p,k='misses'):
            return 1000*r[p][k]/ns[p][0]
        for cfg,t in data.items():
            s,h,m,d=cfg
            assert t.keys()==ns.keys()
            raw=data[s,'raw',m,d]
            default=data[DEFAULT,'raw','tage',d]
            target=data[DEFAULT,'phase','tage',d]
            for p,row in t.items():
                assert raw[p]['misses']-row['corrected']+row['regressed']==row['misses']
                if m=='loop':
                    assert row['misses']==data[s,h,'small',d][p]['misses']-row['loop_saved']+row['loop_cost']
            a={p:mpki(t,p) for p in ns}
            rec=dict(cohort=g,schedule=s,encoding=h,model=m,delay=d,
                     table_bits=3584 if m=='small' else 4096,history_bits=s.split('-')[-1],
                     programs=len(t),total_misses=sum(x['misses'] for x in t.values()),
                     mean_mpki=round(mean(a.values()),6))
            for tag,ref in [('raw_default',default),('raw_matched',raw),('phase_default',target)]:
                diff=[a[p]-mpki(ref,p) for p in ns]
                rec.update({tag+'_delta':round(mean(diff),6),tag+'_median':round(median(diff),6),
                            tag+'_wins':sum(x<0 for x in diff),tag+'_losses':sum(x>0 for x in diff),
                            tag+'_omit_best':round(mean(sorted(diff)[1:]),6)})
            summary.append(rec)
        for d in [0,16]:
            for p,(inst,n) in ns.items():
                def get(h,m):return data[DEFAULT,h,m,d][p]
                raw=get('raw','tage');phase=get('phase','tage')
                f=lambda x:round(1000*x/inst,6)
                primary.append(dict(cohort=g,program=p,delay=d,instructions=inst,branches=n,
                    raw_misses=raw['misses'],phase_misses=phase['misses'],
                    delta_mpki=f(phase['misses']-raw['misses']),
                    changed_input_mpki=f(phase['regressed_changed']-phase['corrected_changed']),
                    unchanged_input_mpki=f(phase['regressed']-phase['regressed_changed']
                                       -phase['corrected']+phase['corrected_changed']),
                    raw_loop_misses=get('raw','loop')['misses'],phase_loop_misses=get('phase','loop')['misses'],
                    phase_on_loop_mpki=f(get('phase','loop')['misses']-get('raw','loop')['misses']),
                    phase_vs_raw_loop_mpki=f(phase['misses']-get('raw','loop')['misses'])))
    check_baselines(groups)
    allocator(work,groups,expected)
    write(work/'counts.csv',allrows)
    write(work/'summary.csv',summary)
    write(work/'primary.csv',primary)
    print(len(allrows),'rows,',len(summary),'grouped comparisons over',sum(COHORTS.values()),'inputs')


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    assess(*map(Path,sys.argv[1:]))
