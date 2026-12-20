"""Independent raw-output audit for E14, E16 and E17. No simulations or driver imports.

python3 -B audit/verify_banks.py /tmp/rsd-e13 --stages e14 e16
python3 -B audit/verify_banks.py /tmp/rsd-e13
Use --partial for provisional checks of completed jobs during a run.
The raw path defaults are e14, relocated/run{pad} and e17/{pad} below the given root.
"""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import geometric_mean

BASE = Path(__file__).resolve().parents[1]
PADS = (0, 4, 64, 256)
DIRECT = ('pc', 'g6', 'g10')
MODES = {'hybrid': 1, 'local': 2, 'global': 3}
STOCK = [(model, 0, 0) for model in (*DIRECT, 'tagged', 'hybrid')]
BANKS = [(model, j, 0) for model in (*MODES, 'tagged') for j in (0, 2)]
BANKS += [(model, 2, 0) for model in DIRECT] + [(model, 2, 1) for model in ('hybrid', 'tagged')]
FIELDS = {
    'cycles': 'Elapsed cycles', 'instructions': 'Num of committed RISC-V-ops',
    'branch_recoveries': 'Num of branch prediction misses',
    'memory_recoveries': 'Num of memory dependency prediction misses',
    'decode_flushes': 'Num of branch prediction misses detected on decode',
}
VECTORS = {
    'RETIRE_STATS': 'conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched',
    'SERVICE_STATS': 'accepted serviced pending peak overflow queued provider_changed provider_skipped',
    'HYBRID_STATS': 'updates disagreements global_correct',
}


def check(ok, what):
    if not ok:
        raise ValueError(what)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def images(pad):
    out = {}
    for group, folder, stem, branch, size in (
            ('old', 'workloads', 'old', 'branch_reference', 5),
            ('extra', 'holdout', 'ext', 'branch_holdout', 6)):
        root = BASE/'e16'/str(pad)
        original = {r['program']: r for r in read(BASE/folder/'reference.csv')}
        refs = read(root/(stem+'-reference.csv')) if pad else list(original.values())
        opcodes = read(root/(stem+'-branches.csv') if pad else BASE/'e12'/(branch+'.csv'))
        by_name = {r['program']: r for r in opcodes}
        check(len(refs) == len(opcodes) == len(by_name) == size and set(original) == set(by_name), group)
        for r in refs:
            p = r['program']
            b = by_name[p]
            regs = [int(x, 16) for x in r['x0_through_x31'].split()]
            check(p not in out and r['instructions'] == b['instructions'] == original[p]['instructions'], p)
            check(r['body_instructions'] == original[p]['body_instructions'], p)
            check(len(regs) == 32 and regs[0] == 0 and regs[10] == int(r['a0'],16) == 0x600d0001, p)
            check(int(r['corrupt_a0'],16) == 0, p)
            out[p] = (group, b, regs+[0x1004]+[0]*32)
    return out


def archives(path, grid, refs, banks):
    rows = read(path)
    data = {(r['program'], r['predictor'], int(r.get('jump',0)), int(r.get('sweep',0))): r for r in rows}
    check(len(rows) == len(data) and set(data) == {(p,*conf) for p in refs for conf in grid}, path)
    for r in rows:
        check(('jump' in r) == ('sweep' in r) == banks, path)
    return data


def audit(d, key, ref):
    p, model, jump, sweep = key
    group, b, expected = ref
    digest = sha256((d/'code.hex').read_bytes()).hexdigest()
    check(digest == b['sha256'], 'image digest')
    check([int(x,16) for x in (d/'reg.out.hex').read_text().split()] == expected, 'integer, PC or FP dump')
    text = (d/'sim.log').read_text()
    check('%Error' not in text and 'Assertion failed' not in text, 'RTL failure')
    lines = [s for s in text.splitlines() if s and s[0].isalpha()]

    def value(prefix):
        found = [line.removeprefix(prefix) for line in lines if line.startswith(prefix)]
        check(len(found) == 1, (prefix,found))
        return found[0].strip()

    mode = MODES.get(model, 0)
    check(value('Simulation result:') == 'pc_goal' and int(value('PC reached PC_GOAL:'),16) == 0x80001004, 'goal')
    check(value('PROBE ') == f"bits {dict(pc=0,g6=6).get(model,10)} reread {int(model in DIRECT)}", 'index/refresh')
    check(value('E12 ') == f"1 {int(model=='tagged')}" and int(value('HYBRID ')) == mode, 'service and provider')
    check(int(value('JUMP ')) == jump and value('SETTING ') == f'-1 455 {sweep}', 'jump and clear')
    check(value('MDMODE ') == '0 PRESET -1 -1 -1 -1', 'memory mode')
    row = dict(program=p, group=group, predictor=model, sha256=digest)
    row.update({k: int(value(label+':')) for k,label in FIELDS.items()})
    for label,names in VECTORS.items():
        row.update(zip(names.split(),map(int,value(label+' ').split()),strict=True))
    check(all(v >= 0 for v in row.values() if isinstance(v,int)), 'negative count')
    check(row['instructions'] == int(b['instructions']) == int(value('Num of committed micro-ops:')), 'retirement count')
    check(row['conditional'] == int(b['conditional']), 'conditional total')
    check(row['jumps_before_goal'] == int(b['jal_before_goal'])+int(b['jalr_before_goal']), 'jump total')
    check(row['unmatched'] == 0 and row['direction_miss'] + row['target_miss'] <= row['conditional'], 'direction count')
    check(row['jump_miss_before_goal'] <= row['jumps_before_goal'], 'jump count')
    markers = [x.split()[1:] for x in lines if x.startswith('MARKER ')]
    check([int(x[0],16) for x in markers] == [0x1008,0x100c], 'marker PCs')
    check(int(markers[0][1]) < int(markers[1][1]) < row['cycles'], 'marker order')

    # E12's shadow PHT is driven even for hybrid or tagged. Count its physical
    # updates and queue pops independently of the selected service path.
    raw = value('UPDATES ').split()
    check(raw[1::2] == ['DIFF','CROSS','QUEUED'], 'shadow labels')
    writes,diff,cross,queued = map(int,raw[::2])
    check(0 <= cross <= diff <= writes == row['serviced'] <= row['cycles'], 'physical updates')
    check(row['accepted'] == writes + row['pending'] and queued + row['pending'] == row['queued'], 'queue accounting')
    check(row['overflow'] == 0 and row['pending'] <= row['peak'] <= min(32,row['queued']), 'queue bounds')
    check(row['accepted'] >= row['conditional'] + (0 if jump else row['jumps_before_goal']), 'training coverage')
    check(row['updates'] == (writes if mode else 0), 'both-bank updates')
    check(row['global_correct'] <= row['disagreements'] <= row['updates'], 'chooser counts')
    enabled, trained, hits, allocated = map(int,value('TAGSTATS ').split())
    check(enabled == int(model not in DIRECT), 'prediction path')
    if model == 'tagged':
        check(0 <= hits <= trained and 0 <= allocated <= trained, 'tagged writes')
        check(trained + row['provider_skipped'] == writes and row['provider_changed'] <= writes, 'provider accounting')
    else:
        check(trained == hits == allocated == row['provider_changed'] == row['provider_skipped'] == 0, 'unexpected tagging')
    # Only the first 40 memory learning requests can be logged. With no
    # injection or suppression every visible request should write unchanged.
    requests = [line.split()[1:] for line in lines if line.startswith('REQUEST ')]
    applied = [line.split()[1:] for line in lines if line.startswith('APPLIED ')]
    check(len(requests) <= 40 and [event+['0'] for event in requests] == applied, 'memory request prefix')
    check(int(markers[1][2]) == row['instructions']-2, 'final marker instruction count')
    erases = int(value('ERASED '))
    check((erases > 0 if sweep else erases == 0), 'sweep')
    # Unarchived values also have to match on replicated E17 controls.
    extra = dict(tag=enabled,tag_train=trained,tag_hits=hits,tag_alloc=allocated,erases=erases,
                 icache_miss_events=int(value('Num of I$ misses:')),counter_diff=diff,threshold_diff=cross)
    return row, extra


def compare(actual, prior):
    check(set(actual) == set(prior), ('columns',set(actual)^set(prior)))
    mismatch = {k:(v,prior[k]) for k,v in actual.items() if str(v) != str(prior[k])}
    check(not mismatch, mismatch)


def verify_sources(hybrid, banks):
    path = 'Processor/Src/FetchUnit/Gshare.sv'
    src = (hybrid/path).read_text()
    actual = (banks/path).read_text()
    choice = '        return dirs[chooseGlobal[pc[10:2]][1]];'
    new = ('        if (hybridMode==2) return dirs[0];\n'
           '        if (hybridMode==3) return dirs[1];\n'+choice)
    check(src.count(choice) == 1 and src.replace(choice,new)==actual, 'unexpected Gshare difference')
    checks = ['return {globalDir[pc[11:2]^hist][1],localDir[pc[10:2]][1]};',
              'registeredProvider[i]<=bothDirs(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);',
              'if (hybridMode!=0) trainBoth(br);',
              'localDir[l]=applyOutcome(localDir[l],br.execTaken);',
              'globalDir[g]=applyOutcome(globalDir[g],br.execTaken);',
              'chooseGlobal[l]=applyOutcome(chooseGlobal[l],br.savedProvider[1]==br.execTaken);',
              'if (br.savedProvider[0]!=br.savedProvider[1]) begin',
              'if (popPhtQueue) begin', 'serve(deferred[headPtr]);',
              'if (phtWE[i]) serve(port.brResult[i]);',
              'next.btbHit[i] && ((jumpMode!=0 && !next.readIsCondBr[i]) ||',
              'pushPhtQueue = port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr);',
              'phtWE[i] = port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr);']
    for fragment in checks:
        check(fragment in actual, fragment)
    print('Gshare.sv source comparison passed. The two forced direction choices are the only changes.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--stages',nargs='+',choices=('e14','e16','e17'),default=('e14','e16','e17'))
    ap.add_argument('--e14',type=Path)
    ap.add_argument('--e16',type=Path,help='directory containing run4, run64, run256')
    ap.add_argument('--e17',type=Path,help='directory containing 0, 4, 64, 256')
    ap.add_argument('--e17-archive',default=str(BASE/'e17'/'{pad}'/'summary.csv'))
    ap.add_argument('--source-check',type=Path,nargs=2,metavar=('HYBRID_TREE','BANKS_TREE'),
                    help='also check the two generated RSD sources for the forced-bank changes')
    ap.add_argument('--partial',action='store_true',help='allow unfinished cases and missing summaries')
    args = ap.parse_args()
    refs = {pad:images(pad) for pad in PADS}
    check(len({b['sha256'] for pad in refs.values() for _,b,_ in pad.values()}) == 44, 'unique image digests')
    prior = {(r['program'],r['predictor']): r for filename in ('summary.csv','holdout.csv')
             for r in read(BASE/'e12'/filename) if r['service']=='1' and r['memory']=='native'
             and r['saved_provider']==str(int(r['predictor']=='tagged'))}
    check(len(prior)==44, 'E12 anchors')
    anchors, total, planned = {}, 0, 0
    if args.source_check:
        verify_sources(*args.source_check)
    for stage,pads in [('e14',(0,)),('e16',PADS[1:]),('e17',PADS)]:
        if stage not in args.stages:
            continue
        bank = stage=='e17'
        grid = BANKS if bank else STOCK
        for pad in pads:
            base = BASE/'e16'/str(pad) if pad else BASE/'e14'
            raw = (args.e16 or args.root/'relocated')/f'run{pad}' if pad else args.e14 or args.root/'e14'
            directory = (args.e17 or args.root/'e17')/str(pad) if bank else raw
            archive = Path(args.e17_archive.format(pad=pad)) if bank else base/'summary.csv'
            expected = {(p,*conf):p+'_'+conf[0]+(f'_{conf[1]}_{conf[2]}' if bank else '')
                        for p in refs[pad] for conf in grid}
            planned += len(expected)
            if not directory.exists() and args.partial:
                continue
            files = {child.name for child in directory.iterdir() if child.is_dir()}
            check(files <= set(expected.values()) and (args.partial or len(files)==len(expected)), (directory,'job grid'))
            sources = [directory/'summary.csv',archive]
            summaries = [archives(x,grid,refs[pad],bank) for x in sources if x.exists() or not args.partial]
            baseline = archives(base/'summary.csv',STOCK,refs[pad],False)
            completed, pairs = {}, 0
            for key,name in expected.items():
                d = directory/name
                if args.partial and (not (d/'reg.out.hex').exists() or 'SERVICE_STATS ' not in (d/'sim.log').read_text()):
                    continue
                p,model,jump,sweep = key
                try:
                    row, extra = audit(d,key,refs[pad][p])
                    if not bank and pad==0 and model!='hybrid':
                        previous = prior[p,model]
                        full = {**row, **extra}
                        fields = set(previous)-{'memory','service','saved_provider'}
                        if model=='tagged':
                            fields -= {'counter_diff','threshold_diff'}
                        compare({k:full[k] for k in fields}, {k:previous[k] for k in fields})
                        pairs += 1
                    if not bank:
                        anchors[pad,key] = (row,extra)
                    elif jump==0 and model in ('hybrid','tagged'):
                        compare(row,baseline[key])
                        if (pad,key) in anchors:
                            check((row,extra)==anchors[pad,key], 'raw stock replay')
                        pairs += 1
                    record = dict(row,jump=jump,sweep=sweep) if bank else row
                    for data in summaries:
                        compare(record,data[key])
                    completed[key] = row
                except Exception as err:
                    raise ValueError(f'{d}: {err}') from err
            total += len(completed)
            if not completed:
                continue
            print(stage,pad,'verified',len(completed),'of',len(expected),'summaries',len(summaries),
                  'anchors',pairs,'peak queue',max(x['peak'] for x in completed.values()),
                  'pending',sum(x['pending'] for x in completed.values()))
            if len(completed)==len(expected):
                for j,s in (((0,0),(2,0),(2,1)) if bank else ((0,0),)):
                    ratios=[completed[p,'tagged',j,s]['cycles']/completed[p,'hybrid',j,s]['cycles'] for p in refs[pad]]
                    print('  jump',j,'sweep',s,'tagged vs hybrid cycles',f'{geometric_mean(ratios)-1:+.4%}')
    print('Provisional' if args.partial else 'Passed',total,'of',planned,'raw jobs')
    print('Direction errors verified against raw retirement totals. No per-branch prediction trace was recorded.')


if __name__ == '__main__':
    main()
