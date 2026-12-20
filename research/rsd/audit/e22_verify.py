"""Raw E22 audit without importing the experiment driver or running simulations.

python3 -B audit/e22_verify.py /tmp/rsd-e18 --source /tmp/rsd-e18/e22a
Use --partial for jobs still in progress or --stages primary matmult0 matmult64681.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
from statistics import geometric_mean

ROOT=Path(__file__).resolve().parents[1]
CORE=('ct0','ct5','ct30')
GRID={
    'anchors':('hybrid0','g100','tagged0'),
    'primary':(*CORE,'cl0','cl5'),
    'matmult0':CORE, 'matmult64681':CORE, 'sweep':CORE,
    'controls':('ct1','ct2','ct3','ct4','ct6','ct7','cb0','xl0'),
    'alternate':('gh0','gh5','ya0','ya5','hybrid5','g105','tagged5')
}
TABLE={'ct':1,'gh':2,'ya':3,'cl':4,'xl':5,'cb':6,'hybrid':0,'g10':0,'tagged':0}
LABELS={
    'cycles':'Elapsed cycles',
    'instructions':'Num of committed RISC-V-ops',
    'branch_recoveries':'Num of branch prediction misses',
    'memory_recoveries':'Num of memory dependency prediction misses',
    'decode_flushes':'Num of branch prediction misses detected on decode'
}
VECTORS={
    'RETIRE_STATS':'conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched',
    'SERVICE_STATS':'accepted serviced pending peak overflow queued provider_changed provider_skipped',
    'HYBRID_STATS':'updates disagreements global_correct',
    'MODEL_EVENTS':'reads writes',
}
MAT='matmult-int'


def check(ok,what):
    if not ok:
        raise ValueError(what)


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def references():
    result={}
    for loc,branch,size in [('workloads','e12/branch_reference.csv',5),
                            ('holdout','e12/branch_holdout.csv',6),
                            ('extended','extended/branches.csv',7)]:
        refs=rows(ROOT/loc/'reference.csv')
        stats={r['program']:r for r in rows(ROOT/branch)}
        check(len(refs)==len(stats)==size,loc)
        for r in refs:
            p=r['program']
            item=stats[p]
            registers=[int(x,16) for x in r['x0_through_x31'].split()]
            check(len(registers)==32 and registers[10]==int(r['a0'],16)==0x600d0001, p)
            check(registers[0]==int(r['corrupt_a0'],16)==0,p)
            check(p not in result and item['instructions']==r['instructions'],p)
            result[p]=(loc,item,registers+[0x1004]+[0]*32)
    check(len(result)==len({x[1]['sha256'] for x in result.values()})==18,'references')
    return result


def source_check(tree):
    src=tree/'Processor/Src'
    for rel in ('compact/tage.hpp','compact/loop.hpp','baselines/models.hpp','e22/direction.cpp'):
        check((ROOT/rel).read_bytes()==(src/Path(rel).name).read_bytes(),rel)
    small=(src/'smaller.hpp').read_text()
    check('array<U8,256> base' in small and ' & 255u;' in small and '== 3584' in small,'reduced model')
    restored=(small.replace('array<U8,256> base','array<U8,512> base').replace(' & 255u;',' & 511u;')
              .replace('256*2 +','512*2 +').replace('== 3584','== 4096')
              .replace('SmallerTage','CompactTage').replace('RSD_SMALLER_TAGE_HPP','RSD_COMPACT_TAGE_HPP'))
    check(restored==(src/'tage.hpp').read_text(),'reduced model edits')
    verilog=(src/'FetchUnit/Gshare.sv').read_text()
    types=(src/'FetchUnit/FetchUnitTypes.sv').read_text()
    check('typedef logic [29:0] BranchGlobalHistoryPath;' in types,'checkpoint width')
    checks=[(ROOT/'e22/advance.svh').read_text(), 'advance(nextBrGlobalHistory,brPredTaken[i])',
            'advance(port.brResult[i].globalHistory,port.brResult[i].execTaken)',
            'nextBrGlobalHistory = port.brResult[i].globalHistory;',
            'if (historyMode==30) return {h[28:0],y};',
            'assert(historyMode==30 || nextBrGlobalHistory[29:10]==0);',
            'assert(historyMode==30 || br.globalHistory[29:10]==0);',
            'assert(useTagged==1 && serviceMode==1 && jumpMode==2 && hybridMode==0);',
            'e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);',
            'taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);',
            'serve(deferred[headPtr]);','if (phtWE[i]) serve(port.brResult[i]);',
            'pushPhtQueue = port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr);',
            'phtWE[i] = port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr);']
    for line in checks:
        check(line in verilog,line)
    # Check the lowered C++ order as well as the source. The recorded Verilator
    # version places all read and update call sites in the same generated file.
    objs=tree/'Processor/Project/Verilator/obj_dir'
    calls=[]
    for path in objs.glob('VTestMain___024root*.cpp'):
        body=path.read_text()
        matches=re.findall(r'e22_(read|update)_TOP\(vlSelfRef',body)
        if matches:
            calls.append(matches)
    check(len(calls)==1 and calls[0][0]=='read' and 'update' in calls[0] and
          'read' not in calls[0][calls[0].index('update'):], ('DPI sites',calls))
    check('--assert' in (src/'Makefiles/Verilator.inc.mk').read_text(),'assertions')
    print('Generated RSD and model sources checked. The compiled lane reads precede service calls.')


def single(lines,prefix):
    found=[s[len(prefix):].strip() for s in lines if s.startswith(prefix)]
    check(len(found)==1,(prefix,found))
    return found[0]


def numbers(lines,label):
    return list(map(int,single(lines,label+' ').split()))


def memory_events(lines,stage,cycles):
    force=int(stage[len('matmult'):]) if stage.startswith('matmult') else -1
    focus=454 if force>=0 else 455
    sweep=stage=='sweep'
    check(numbers(lines,'SETTING')==[force,focus,int(sweep)],'memory controls')
    check(single(lines,'MDMODE ')=='0 PRESET -1 -1 -1 -1','memory defaults')
    requests=[tuple(map(int,s.split()[1:])) for s in lines if s.startswith('REQUEST ')]
    writes=[tuple(map(int,s.split()[1:])) for s in lines if s.startswith('APPLIED ')]
    raw=[s.split() for s in lines if s.startswith('MD_EVENT ')]
    check([(int(s[1])+1,int(s[3])) for s in raw]==[(c,i) for c,_,i in requests[:20]],'event edge')
    check(len(requests)<=40 and all(0<=i<1024 for _,_,i in requests),'request prefix')
    check([t[0] for t in writes]==sorted({t[0] for t in writes}),'write order')
    normal=[(*r,0) for r in requests if force<0 or r[2]!=focus]
    check(normal==[w for w in writes if w[-1]==0],'normal writes')
    injected=[w for w in writes if w[-1]!=0]
    check(len(injected)==int(force>0) and all(w[1:]==(force,454,1) for w in injected),'injection')
    erases,=numbers(lines,'ERASED')
    possible=cycles//64-sum(c%64==0 for c,_,_ in requests)
    if sweep:
        check(0<erases<=possible and (len(requests)==40 or erases==possible),'clear schedule')
    else:
        check(erases==0,'unexpected clear')
    return requests,writes,erases


def verify(d,stage,p,model,ref,anchor):
    _,b,regs=ref
    data=(d/'sim.log').read_text()
    check('Assertion failed' not in data and '%Error' not in data,'RTL failure')
    lines=[s for s in data.splitlines() if s and s[0].isalpha()]
    digest=sha256((d/'code.hex').read_bytes()).hexdigest()
    check(digest==b['sha256'],'image hash')
    check([int(s,16) for s in (d/'reg.out.hex').read_text().split()]==regs,'integer/PC/FP')
    family=next(f for f in TABLE if model.startswith(f))
    mode=int(model[len(family):])
    code=TABLE[family]
    check(single(lines,'Simulation result:')=='pc_goal' and single(lines,'PC reached PC_GOAL:')=='80001004','goal')
    check(single(lines,'PROBE ')==f'bits 10 reread {int(family=="g10")}','refresh mode')
    check(numbers(lines,'E22')==[mode,code] and numbers(lines,'JUMP')==[2],'encoding')
    check(numbers(lines,'E12')==[1,int(family=='tagged')] and numbers(lines,'HYBRID')==[int(family=='hybrid')],'service')
    row=dict(program=p,model=family,mode=mode,sweep=int(stage=='sweep'),sha256=digest)
    row.update({k:int(single(lines,label+':')) for k,label in LABELS.items()})
    for prefix,names in VECTORS.items():
        row.update(zip(names.split(),numbers(lines,prefix),strict=True))
    check(all(v>=0 for v in row.values() if isinstance(v,int)),'negative counter')
    check(row['instructions']==int(b['instructions'])==int(single(lines,'Num of committed micro-ops:')),'retired total')
    check(row['conditional']==int(b['conditional']) and row['jumps_before_goal']==
          int(b['jal_before_goal'])+int(b['jalr_before_goal']),'retired branch counts')
    check(row['direction_miss']+row['target_miss']<=row['conditional'] and
          row['jump_miss_before_goal']<=row['jumps_before_goal'],'error counts')
    check(row['unmatched']==row['overflow']==0 and row['pending']<=row['peak']<=32,'coverage')
    check(row['accepted']==row['serviced']+row['pending'] and row['accepted']>=row['conditional'],'service totals')
    check(row['writes']==(row['serviced'] if code else 0) and
          row['reads']==(2*row['cycles'] if code else 0),'DPI traffic')
    shadow=single(lines,'UPDATES ').split()
    check(shadow[1::2]==['DIFF','CROSS','QUEUED'],'shadow statistics')
    issued,diff,cross,popped=map(int,shadow[::2])
    check(0<=cross<=diff<=issued==row['serviced']<=row['cycles'],'physical service')
    check(popped+row['pending']==row['queued'],'queue pops')
    check(row['updates']==(issued if family=='hybrid' else 0) and
          row['global_correct']<=row['disagreements']<=row['updates'],'hybrid path')
    enabled,trains,hits,alloc=numbers(lines,'TAGSTATS')
    check(enabled==int(family!='g10'),'direction source')
    if family=='tagged':
        check(trains+row['provider_skipped']==issued and 0<=max(hits,alloc)<=trains,'tagged writes')
    else:
        check(trains==hits==alloc==row['provider_skipped']==row['provider_changed']==0,'unexpected tag writes')
    if stage=='anchors':
        prior=anchor[p,family]
        check(all(str(row[k])==v for k,v in prior.items() if k not in ('group','predictor','jump')),'E17')
    history=memory_events(lines,stage,row['cycles'])
    return row,history


def report(rows,cohorts,label):
    for cohort,names in cohorts.items():
        for vs in ('ct0','ct30'):
            if not all((p,k) in rows for p in names for k in ('ct5',vs)):
                continue
            ratios=[rows[p,'ct5']['cycles']/rows[p,vs]['cycles'] for p in names]
            delta=sum(rows[p,'ct5']['direction_miss']-rows[p,vs]['direction_miss'] for p in names)
            loo=[geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(len(names))]
            print(label,cohort,'ct5 vs',vs,'cycles',f'{geometric_mean(ratios)-1:+.4%}',
                  'wins/ties/losses',sum(x<1 for x in ratios),ratios.count(1),sum(x>1 for x in ratios),
                  'leave-one-out',f'{min(loo)-1:+.4%}',f'{max(loo)-1:+.4%}','net direction errors',f'{delta:+}')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--source',type=Path,help='generated E22 RSD tree')
    ap.add_argument('--stages',nargs='+',choices=tuple(GRID),default=tuple(GRID))
    ap.add_argument('--partial',action='store_true')
    ap.add_argument('--archive',type=Path,help='also require archived stage CSVs under this directory')
    args=ap.parse_args()
    if args.source:
        source_check(args.source)
    refs=references()
    dev=[p for p,(loc,_,_) in refs.items() if loc!='extended']
    groups={'development':dev,'extended':[p for p in refs if p not in dev],
            'all':list(refs),'without-matmult':[p for p in refs if p!=MAT]}
    anchors={(r['program'],r['predictor']):r for r in rows(ROOT/'e17/0/summary.csv')
             if r['jump']=='2' and r['sweep']=='0'}
    allrows={}
    target={}
    for stage in args.stages:
        d=args.root/stage
        names=[MAT] if stage.startswith('matmult') else dev if stage in ('anchors','controls') else list(refs)
        expected={p+'_'+m:(p,m) for p in names for m in GRID[stage]}
        if not d.exists() and args.partial:
            continue
        found={x.name for x in d.iterdir() if x.is_dir()}
        check(found<=set(expected) and (args.partial or len(expected)==len(found)),(stage,'grid'))
        finished={}
        for subdir,(p,m) in expected.items():
            path=d/subdir
            if args.partial and (not (path/'reg.out.hex').exists() or 'ERASED ' not in (path/'sim.log').read_text()):
                continue
            try:
                rec,events=verify(path,stage,p,m,refs[p],anchors)
            except Exception as err:
                raise ValueError(f'{path}: {err}') from err
            finished[p,m]=rec
            if p==MAT and m in CORE:
                target[stage,m]=events
        sources=[d/'summary.csv']
        if args.archive:
            candidates=(args.archive/(stage+'.csv'),args.archive/stage/'summary.csv')
            sources.append(next((p for p in candidates if p.exists()),candidates[0]))
        for f in sources:
            if args.partial and not f.exists():
                continue
            prior=rows(f)
            check(len(prior)==len(expected) and
                  {r['program']+'_'+r['model']+r['mode'] for r in prior}==set(expected),f)
            for archived in prior:
                key=archived['program'],archived['model']+archived['mode']
                check({k:str(v) for k,v in finished[key].items()}==archived,(f,key))
        allrows[stage]=finished
        if not finished:
            continue
        values=list(finished.values())
        print(stage,len(values),'of',len(expected),'verified. Peak occupancy',max(x['peak'] for x in values),
              'pending',sum(x['pending'] for x in values),'DPI reads',sum(x['reads'] for x in values),
              'updates',sum(x['writes'] for x in values))
        if stage in ('primary','sweep'):
            report(finished,groups,stage)
    print('Matmult-int events use one-based physical edges, retired count, MDT index and write injection flag.')
    for (stage,model),(requests,writes,erases) in target.items():
        row=allrows[stage][MAT,model]
        print(stage,model,'cycles',row['cycles'],'errors',row['direction_miss'],'requests',requests,
              'writes',writes,'clears',erases)
    print('Provisional' if args.partial else 'Passed',sum(map(len,allrows.values())),'raw RSD jobs.')


if __name__=='__main__':
    main()
