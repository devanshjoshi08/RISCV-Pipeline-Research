#!/usr/bin/env python3
"""Derive the parameter-study report from measured CSV rows."""
import csv, math, json
from pathlib import Path
D=Path(__file__).resolve().parent
rows=list(csv.DictReader((D.parent/'parameter_sweep.csv').open()))
for r in rows:
    for k in ('stage','pht_depth','history_bits','btb_depth','cycles','instructions','branches','mispredictions'): r[k]=int(r[k])
    for k in ('matched_sgf_speedup','speedup_over_current_same_design','mpki','cpi'): r[k]=float(r[k])
assert len(rows)==900, f'Incomplete matrix: {len(rows)} rows'
assert len({(r['key'],r['stage'],r['design'],r['benchmark']) for r in rows})==900
current='p64_h6_b32'
configs=sorted({r['key'] for r in rows},key=lambda k:next((r['pht_depth'],r['history_bits'],r['btb_depth']) for r in rows if r['key']==k))
stages=(6,7,8)
gm=lambda xs:math.exp(sum(map(math.log,xs))/len(xs))
pct=lambda v:format(100*(v-1), '+.6f' if 0<abs(100*(v-1))<0.0005 else '+.3f')+'%'
def subset(c,s,d='sgf'):return [r for r in rows if r['key']==c and r['stage']==s and r['design']==d]
def score(c,s,d='sgf',field='matched_sgf_speedup'):return gm([r[field] for r in subset(c,s,d)])
def label(c):
    r=subset(c,6)[0];return f"{r['pht_depth']}/{r['history_bits']}/{r['btb_depth']}"
def best(s,d):return max(configs,key=lambda c:score(c,s,d,'speedup_over_current_same_design'))
def table(headers,data):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,row))+' |' for row in data])
lines=[]
def add(s=''):lines.append(s)
manifest=json.loads((D/'manifest.json').read_text())
add('# Matched predictor parameter study')
add('\nSimulation-only study of 15 settings × three pipeline depths × two designs × ten workloads: **900 completed runs and 450 matched pairs**. All instruction counts, branch counts, and published result words match within pairs and across settings for each pipeline depth. The 60 current-setting runs reproduce the existing Verilator results exactly. Canonical RTL and earlier results were preserved.')
add('\nSettings are written **PHT entries / history bits / BTB entries**. RAS depth is always four; SGF `CONF_FILTER` is always zero.')
add('\n'+table(['Question','Measured answer'],[
['Is the current 64/6/32 reasonable?', 'Yes, it is a reasonable compact simulation reference: the fastest tested SGF improves its full-suite score by only 0.400–0.434%, despite a 16× larger PHT. It is not cycle-optimal, and baseline benefits more from shorter history. Simulation alone cannot establish an area/timing optimum.'],
['Best baseline overall?', '; '.join(f'{s}-stage: {label(best(s,"baseline"))} ({pct(score(best(s,"baseline"),s,"baseline","speedup_over_current_same_design"))} versus current baseline)' for s in stages)],
['Best SGF overall?', '; '.join(f'{s}-stage: {label(best(s,"sgf"))} ({pct(score(best(s,"sgf"),s,"sgf","speedup_over_current_same_design"))} versus current SGF)' for s in stages)],
['Consistent SGF advantage at matched size?', f'Suite geomean is positive in {sum(score(c,s)>1 for c in configs for s in stages)}/45 setting/stage combinations. Individual workloads can regress; every regression is listed below.'],
['Sensitive to GHR/PHT size?', '; '.join(f'{s}-stage matched advantage across all tested settings ranges from {pct(min(score(c,s) for c in configs))} to {pct(max(score(c,s) for c in configs))}' for s in stages)+'. Fixed-PHT history rows separate history effects from PHT capacity.'],
['Substantially above the current ~1.5–1.8%?', '; '.join(f'{s}-stage peak {pct(max(score(c,s) for c in configs))} at {label(max(configs,key=lambda c:score(c,s)))} (current {pct(score(current,s))})' for s in stages)+'. The increase is only 0.265/0.371/0.355 percentage points for stages 6/7/8, respectively: a modest absolute improvement, not a substantial jump. A larger SGF/baseline ratio is not necessarily the fastest SGF configuration.']]))
add('\n## Method and safe parameter scope')
add('\nThe source defaults are PHT64, BTB32 and RAS4 in `rtl/branch_predictor.sv` and `rtl/branch_predictor_sgf.sv`; history width is originally `$clog2(PHT_DEPTH)`. The leading baseline comments mention obsolete capacities; the declarations control this study. The native coupled sweep uses PHT16/32/64/128/256/512/1024 and history4/5/6/7/8/9/10. Independent history tests use PHT64 with history2/4/5/6, and PHT256 with history4/6/8. BTB tests use 16/32/64/128 entries at PHT64/history6. Duplicate settings are run once.')
add('\nOnly isolated snapshots change. A `HISTORY_BITS` parameter controls the existing history registers, shifts and SGF history ports. Shorter histories are explicitly zero-extended into the existing PC-XOR index; histories never exceed the index width, so no folding or new hash is introduced. All four checkpoint signals and the existing three checkpoint registers in each SGF top follow that width, including reset literals. Their enables, stage placement and recovery logic are unchanged. PHT counters remain two-bit saturating counters with their original initialization. Existing speculative/committed history update conditions and BTB behavior are preserved exactly. RAS capacity is not swept because pointers and interfaces are hard-coded to two bits. Confidence filtering is not swept because it changes predictor behavior.')
add('\nBaseline and SGF have identical PHT, history length, BTB and RAS settings in every pair. SGF retains its existing extra speculative history and checkpoint state; matching capacity does not mean identical total implementation area.')
add('\nThe full current suite is taken directly from `scripts/run_sgf_evaluation.py:benchmarks()`: '+', '.join(f'`{x}`' for x in manifest['benchmark_names'])+'. Existing prebuilt instruction/data images, 4,096-word memories, reset sequence, halt rule and performance-counter windows are reused. No workload or input was selected after inspecting results.')
add('\nCPI = cycles/instructions; MPKI = 1,000 × mispredictions/instructions; matched speedup = baseline cycles/SGF cycles. Each stage’s suite score is exp(mean(log(per-workload speedup))) over all ten equally weighted workloads. Same-design tuning scores compare the candidate against 64/6/32 of that same design and stage. We do not pool stages or sum cycles across unequal workloads. These are deterministic cycle simulations, so repeated identical runs would not provide independent statistical samples. Speedup assumes equal clock frequency; no synthesis, area, power or Fmax claim is made.')
add('\n## Full-suite capacity results')
add('\nEach cell is the percent change in the geomean speed ratio; positive is faster. “Baseline/current” and “SGF/current” rank absolute tuning benefit separately from the matched SGF advantage.')
for s in stages:
    add(f'\n### {s}-stage')
    data=[]
    for c in configs:
        rs=subset(c,s); wins=sum(r['matched_sgf_speedup']>1 for r in rs);losses=sum(r['matched_sgf_speedup']<1 for r in rs)
        data.append([label(c)+(' (current)' if c==current else ''),pct(score(c,s)),pct(score(c,s,'baseline','speedup_over_current_same_design')),pct(score(c,s,'sgf','speedup_over_current_same_design')),f'{wins}/{10-wins-losses}/{losses}'])
    add('\n'+table(['PHT/H/BTB','SGF / matched baseline','Baseline / current baseline','SGF / current SGF','Workload wins/ties/losses'],data))
add('\n## Sensitivity interpretation')
add('\nWith native coupled PHT/history sizing (BTB32), SGF gains remain positive from PHT16 through PHT1024. They are not monotonic: matched gain peaks at PHT512/history9, then decreases at PHT1024/history10, even though PHT1024 gives the best SGF cycle score. Increasing table size can help both designs and therefore need not increase their performance ratio.')
add('\nAt fixed PHT64/BTB32, history2 reduces SGF’s matched geomean advantage to 0.634%, 0.531% and 0.460% across stages 6/7/8, versus 1.757%, 1.682% and 1.533% at history6. This mainly reflects a stronger baseline: history2 improves baseline by about 1.0–1.2%, while SGF is nearly unchanged versus its current setting. At fixed PHT256, increasing history4 → history6 → history8 increases SGF’s matched advantage at every stage (6-stage: 1.219% → 1.678% → 1.740%; 7-stage: 1.057% → 1.682% → 1.774%; 8-stage: 0.887% → 1.578% → 1.654%). Thus the advantage persists, but its magnitude is meaningfully history-sensitive.')
add('\nWith PHT64/history6 fixed, increasing BTB16 → 32 → 64 → 128 gives small, monotonic full-suite cycle improvements in both designs and small increases in SGF’s relative benefit. BTB128 improves SGF over current by only 0.321%, 0.243% and 0.249%. These tests isolate BTB capacity; the matrix is not a full factorial search of PHT/history/BTB combinations.')
add('\nEvery tested setting has at least one workload regression. The largest matched slowdown is about 1.905% on `bench_branch_heavy` at 64/2/32 in the 6-stage pipeline. Larger histories also introduce tiny regressions in workloads such as `edn` and `matmult-int`, and PHT1024 makes `bench_branch_heavy` slower than its matched baseline at stages 7 and 8. A positive suite geomean does not imply a per-workload guarantee.')
add('\n## Best cycle configurations and tuning regressions')
add('\n“Best” here means the highest full-suite same-design geomean among this finite matrix, with no area constraint. It is not a global optimum. The best baseline and best SGF may use different capacities; comparing those two directly is not evidence of a matched-capacity SGF benefit.')
data=[]
for s in stages:
    for d in ('baseline','sgf'):
        c=best(s,d); rs=subset(c,s,d); bad=[r for r in rs if r['speedup_over_current_same_design']<1]
        data.append([s,d,label(c),pct(score(c,s,d,'speedup_over_current_same_design')),'; '.join(f"{r['benchmark']} {pct(r['speedup_over_current_same_design'])}" for r in bad) or 'None'])
add('\n'+table(['Stage','Design','Best PHT/H/BTB','Geomean versus current same design','Workloads slower than current same design'],data))
add('\n## Every matched SGF workload regression')
add('\nNegative values below mean SGF takes more cycles than the baseline with exactly the same setting. Ties are not regressions. Tiny regressions are retained rather than rounded away during selection. The CSV contains every workload, including wins and ties, along with cycles, instruction/branch counts, mispredictions, MPKI, CPI and result words.')
data=[]
for c in configs:
    for s in stages:
        bad=[r for r in subset(c,s) if r['matched_sgf_speedup']<1]
        if bad:data.append([label(c),s,'; '.join(f"{r['benchmark']} {pct(r['matched_sgf_speedup'])}" for r in bad)])
add('\n'+table(['PHT/H/BTB','Stage','Regressions versus matched baseline'],data))
add('\n## Evidence and limits')
add('\nChecks establish equality of the existing benchmark-published instruction counts, branch counts and `dmem[4]` result word, not formal architectural equivalence or a full memory comparison. In particular, CoreMark publishes its iteration count in this word, so the CSV’s inherited `checksum` field is not a CoreMark CRC. No stronger correctness claim is implied. All configurations completed without timeout or missing result records.')
add('\nSimulator: '+manifest['verilator_version']+'. The new matrix was run with Verilator; existing canonical Icarus/Verilator cross-checks are historical supporting evidence, not a second-simulator sweep of these new settings. Snapshot diffs and compiler logs are retained for review.')
add('\nReproduce from the repository root:\n\n```sh\npython3 results_new/parameter_sweep_study/run_sweep.py --jobs 4\npython3 results_new/parameter_sweep_study/verify_outputs.py\npython3 results_new/parameter_sweep_study/write_report.py\n```')
add('\nStudy artifacts: `parameter_sweep_study/manifest.json` records source/image hashes and configuration identity; `snapshots/*/snapshot.diff` records every RTL adaptation; `logs/` contains compiler and simulation outputs; `raw_results.json` preserves measured rows; `validation.json` records pair checks and source preservation. `preexisting_tracked_hashes.json` and `preservation_audit.json` cover all previously tracked files. The CSV repeats the pair-level `matched_sgf_speedup` on both design rows; `speedup_over_current_same_design` is specific to each row’s design. No canonical configuration was selected or installed.')
(D.parent/'parameter_sweep_report.md').write_text('\n'.join(lines)+'\n')
print('Wrote parameter_sweep_report.md')
