"""Independent archived E27, E29 and E30 cross-check and matched comparisons."""
from collections import defaultdict
import csv
import hashlib
from math import exp, fsum, log
from pathlib import Path
import re
import sys
import tarfile

R=Path(__file__).resolve().parents[1]
if not __debug__:
    raise RuntimeError('Enable assertions')
MODES={'ct30','ct31','ct35','ct36','ct37','cl30','cl31'}
GRIDS={'guard':MODES,'clear':MODES,'hard':{'ct30','ct31'},'gehl':{'wg30','wg31','wg35','wg36'}}
CASES={27:['guard'],29:['hard','clear'],30:['gehl']}
GROUPS={'Dev':set(),'New':set()}
ARCH={}
TABLE={'ct':1,'cl':4,'wg':7}
ROWS={}
COUNTS={}
PATHS={}

def read_csv(f):
    with (R/f).open() as data:
        return list(csv.DictReader(data))

for dirname,branches in [('workloads','e12/branch_reference.csv'),('holdout','e12/branch_holdout.csv'),
                          ('extended','extended/branches.csv'),('unseen','unseen/branches.csv')]:
    br={d['program']:d for d in read_csv(branches)}
    for cpu in read_csv(dirname+'/reference.csv'):
        p=cpu['program']
        assert p not in ARCH
        b=br.pop(p)
        assert b['instructions']==cpu['instructions'] and cpu['a0']=='600d0001' and int(cpu['corrupt_a0'],16)==0
        ARCH[p]=b,[int(v,16) for v in cpu['x0_through_x31'].split()]+[0x1004]+[0]*32
        GROUPS['New' if dirname=='unseen' else 'Dev'].add(p)
    assert not br
assert [len(g) for g in GROUPS.values()]==[18,8]

def check_log(text,p,arm,where):
    b,_=ARCH[p]
    mode=arm[2:]
    table=arm[:2]
    sweep=int(where=='clear')
    assert 'Assertion failed' not in text and 'prediction mismatch' not in text
    meta,_,footer=text.partition('PC reached PC_GOAL: 80001004')
    assert footer and 'Simulation result: pc_goal' in footer
    header=set(meta[:600].splitlines())
    assert {'E22 '+mode+' '+str(TABLE[table]),'E12 1 0','PROBE bits 10 reread 0','JUMP 2','HYBRID 0',
            'SETTING -1 455 '+str(sweep),'MDMODE 0 PRESET -1 -1 -1 -1'}<=header
    def values(k):
        val,=re.findall('^'+re.escape(k)+r' +([ 0-9]+)$',footer,re.M)
        return [int(v) for v in val.split()]
    def val(k):
        x,=values(k)
        return x
    rec=dict(program=p,model=table,mode=mode,sweep=sweep,sha256=b['sha256'],cycles=val('Elapsed cycles:'),
             instructions=val('Num of committed RISC-V-ops:'),
             memory_recoveries=val('Num of memory dependency prediction misses:'),
             branch_recoveries=val('Num of branch prediction misses:'),
             decode_flushes=val('Num of branch prediction misses detected on decode:'))
    fields={'RETIRE_STATS':'conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched',
            'SERVICE_STATS':'accepted serviced pending peak overflow queued provider_changed provider_skipped',
            'MODEL_EVENTS':'reads writes','HYBRID_STATS':'updates disagreements global_correct'}
    for k,names in fields.items():
        rec.update(zip(names.split(),values(k),strict=True))
    assert rec['instructions']==int(b['instructions']) and rec['conditional']==int(b['conditional'])
    assert rec['jumps_before_goal']==int(b['jal_before_goal'])+int(b['jalr_before_goal'])
    assert rec['reads']==2*rec['cycles'] and rec['accepted']==rec['serviced']+rec['pending']
    assert rec['writes']==rec['serviced']<=rec['cycles'] and rec['peak']<=32
    assert rec['unmatched']==rec['overflow']==rec['updates']==0
    assert values('TAGSTATS')==[1,0,0,0]
    erased=val('ERASED')
    assert (erased>0)==bool(sweep) and erased<=rec['cycles']//64
    assert (values('SPEC_LOOP')==[0]*5)==(table!='cl')
    COUNTS[where,p,arm]=val('SUPPRESSED'),erased
    if where=='hard':
        assert val('E24_COUNTS')==rec['reads']
        trace=hashlib.sha256()
        errors=count=0
        for m in re.finditer(r'^SITE (\d+) (\d+) ([01]) ([01])$',meta,re.M):
            pc,h,pred,y=m.groups()
            trace.update((pc+' '+y+'\n').encode())
            assert int(h)<2**30
            errors+=pred!=y
            count+=1
        assert count==rec['conditional'] and errors==rec['direction_miss']
        assert PATHS.setdefault(p,trace.digest())==trace.digest()
    return rec

def stage(s):
    expect={}
    for kind in CASES[s]:
        for sample,names in GROUPS.items():
            label=kind+sample
            table=read_csv(f'e{s}/{label}.csv')
            assert len(table)==len(names)*len(GRIDS[kind])
            for line in table:
                p=line['program']
                arm=line['model']+line['mode']
                key=label+'/'+p+'_'+arm
                assert key not in expect and p in names and arm in GRIDS[kind]
                expect[key]=(kind,p,arm,line)
    found=defaultdict(set)
    with tarfile.open(R/f'e{s}/records.tar.xz','r|xz') as t:
        for item in t:
            key,name=item.name.rsplit('/',1)
            kind,p,arm,line=expect[key]
            assert item.isfile() and name not in found[key]
            found[key].add(name)
            raw=t.extractfile(item).read()
            if name=='code.sha256':
                assert raw.decode().split()==[ARCH[p][0]['sha256'],'code.hex']
                if len(sys.argv)>2:
                    assert hashlib.sha256((Path(sys.argv[2])/key/'code.hex').read_bytes()).hexdigest()==line['sha256']
            elif name=='reg.out.hex':
                assert [int(v,16) for v in raw.split()]==ARCH[p][1]
            elif name=='sim.log':
                rec=check_log(raw.decode(),p,arm,kind)
                assert {k:str(v) for k,v in rec.items()}==line,key
                ROWS[kind,p,arm]=rec
    assert found.keys()==expect.keys()
    assert all(files=={'code.sha256','reg.out.hex','serial.out.txt','sim.log'} for files in found.values())
    print('E'+str(s),'validated runs',len(expect))

def signs(a):
    return sum(v<0 for v in a),sum(v==0 for v in a),sum(v>0 for v in a)

def compare(a,b,sweep,omit_mm=False,cohort="Both"):
    def pick(x,p):
        kind='gehl' if x.startswith('wg') else ('clear' if sweep else 'guard')
        return ROWS[kind,p,x]
    names=sorted(ARCH if cohort=='Both' else GROUPS[cohort])
    pairs={p:(pick(a,p),pick(b,p)) for p in names if not (omit_mm and p=='matmult-int')}
    def delta(field):
        return [x[field]-y[field] for x,y in pairs.values()]
    cycles=delta('cycles')
    errors=delta('direction_miss')
    mem=delta('memory_recoveries')
    logs={p:log(x['cycles']/y['cycles']) for p,(x,y) in pairs.items()}
    def change(skip=None):
        vec=[v for p,v in logs.items() if p!=skip]
        return 100*(exp(fsum(vec)/len(vec))-1)
    loo={p:change(p) for p in pairs}
    wins,ties,losses=signs(cycles)
    dw,dt,dl=signs(errors)
    lower=min(loo,key=loo.get)
    upper=max(loo,key=loo.get)
    dmpki=fsum(1000*(x['direction_miss']-y['direction_miss'])/x['instructions'] for x,y in pairs.values())/len(pairs)
    return dict(policy='rotating' if sweep else 'default',test=a,control=b,n=len(pairs),cycle_pct=f'{change():.6f}',
                wins=wins,ties=ties,losses=losses,loo_min_pct=f'{loo[lower]:.6f}',omit_min=lower,
                loo_max_pct=f'{loo[upper]:.6f}',omit_max=upper,
                test_errors=sum(x['direction_miss'] for x,_ in pairs.values()),
                control_errors=sum(y['direction_miss'] for _,y in pairs.values()),
                net_errors=sum(errors),dmpki=f'{dmpki:.6f}',fewer=dw,equal=dt,more=dl,net_cycles=sum(cycles),
                memory_changed=sum(v!=0 for v in mem),net_memory=sum(mem),
                branch_recovery_delta=sum(delta('branch_recoveries')),decode_delta=sum(delta('decode_flushes')))

for s in CASES:
    stage(s)
assert len(ROWS)==520 and len(PATHS)==26
for p in ARCH:
    for arm in GRIDS['hard']:
        assert ROWS['hard',p,arm]==ROWS['guard',p,arm] and COUNTS['hard',p,arm]==COUNTS['guard',p,arm]
for field in ['reads','conditional']:
    print('E29 matched E27',field,sum(row[field] for (kind,p,arm),row in ROWS.items() if kind=='hard'))
print('Matched instructions',sum(int(a[0]['instructions']) for a in ARCH.values()))
print('Matched retired conditionals',sum(int(a[0]['conditional']) for a in ARCH.values()))
print('E29 rotating clear events',sum(er for (_,er) in COUNTS.values()))
for k,a in [('guard','ct'),('clear','ct'),('gehl','wg')]:
    changed=[p for p in sorted(ARCH) if ROWS[k,p,a+'31']['memory_recoveries']!=ROWS[k,p,a+'30']['memory_recoveries']]
    print(k,'raw-to-phase memory changed',len(changed),','.join(changed))
    signs_by_name={p:ROWS[k,p,a+'31']['cycles']-ROWS[k,p,a+'30']['cycles'] for p in ARCH}
    print(k,'losses',','.join(p for p in sorted(ARCH) if signs_by_name[p]>0))
common=[('ct31',x) for x in ['ct30','ct35','ct36','ct37','cl30','cl31']]+[('cl31','cl30'),('cl31','ct30'),('ct35','ct30'),('ct36','ct30')]
more=[('wg31',x) for x in ['wg30','wg35','wg36','ct31','ct30']]+[('wg30','ct30'),('ct31','wg30'),('wg35','wg30'),('wg36','wg30')]
rows=[]
for sweep in (False,True):
    for a,b in (common if sweep else common+more):
        rows.extend(compare(a,b,sweep,drop) for drop in (False,True))
with Path(sys.argv[1]).open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

# Match the final shared summary only after computing the archive-derived metrics.
checked=set()
for line in (R/'discovery/results.txt').read_text().splitlines():
    label=line[:21].strip()
    if not label.startswith(('guard ','clear ','GEHL ')):
        continue
    group,sample,*drop=label.split()
    data=line[21:].replace('/',' ').split()
    a,b,n,pct,w,t,l,miss,mpki,omit=data
    idx=(label,a,b)
    assert idx not in checked
    checked.add(idx)
    d=compare(a,b,group=='clear',bool(drop),sample)
    assert [d[k] for k in ('n','wins','ties','losses','net_errors')]==list(map(int,(n,w,t,l,miss))),idx
    for actual,key in [(pct,'cycle_pct'),(mpki,'dmpki'),(omit,'loo_max_pct')]:
        assert abs(float(actual)-float(d[key]))<=0.0000051,(idx,key)
assert len(checked)==75
print('Matched discovery results',len(checked))
