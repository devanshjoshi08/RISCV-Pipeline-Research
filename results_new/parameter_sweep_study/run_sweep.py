#!/usr/bin/env python3
"""Isolated matched-capacity simulation study; canonical RTL/results are read-only."""
from __future__ import annotations
import argparse, csv, difflib, hashlib, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import run_sgf_evaluation as evaluation
STUDY = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def configurations():
    values = [(2**h, h, 32) for h in range(4, 11)]
    values += [(64,h,32) for h in (2,4,5)] + [(256,h,32) for h in (4,6)]
    values += [(64,6,b) for b in (16,64,128)]
    return [dict(key=f'p{p}_h{h}_b{b}', pht_depth=p, history_bits=h, btb_depth=b, ras_depth=4, conf_filter=0) for p,h,b in values]

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f'Expected one occurrence: {old!r}, found {text.count(old)}')
    return text.replace(old,new)

def parameterize(path, text, config):
    p,h,b = config['pht_depth'],config['history_bits'],config['btb_depth']
    if path.name in ('branch_predictor.sv','branch_predictor_sgf.sv'):
        text = replace_once(text, 'parameter PHT_DEPTH  = 64,', f'parameter PHT_DEPTH  = {p},\n  parameter HISTORY_BITS = {h},')
        text = replace_once(text, 'parameter BTB_DEPTH  = 32,', f'parameter BTB_DEPTH  = {b},')
        if path.name == 'branch_predictor.sv':
            text = replace_once(text, 'logic [PHT_IDX-1:0] ghr;', 'logic [HISTORY_BITS-1:0] ghr;')
            for pc in ('pc_if','update_pc'):
                text = replace_once(text, f'{pc}[PHT_IDX+1:2] ^ ghr', f'{pc}[PHT_IDX+1:2] ^ {{{{(PHT_IDX-HISTORY_BITS){{1\'b0}}}}, ghr}}')
            text = replace_once(text, 'ghr[PHT_IDX-2:0]', 'ghr[HISTORY_BITS-2:0]')
        else:
            if text.count('[$clog2(PHT_DEPTH)-1:0]') != 3:
                raise RuntimeError('Unexpected SGF port widths')
            text = text.replace('[$clog2(PHT_DEPTH)-1:0]','[HISTORY_BITS-1:0]')
            for name in ('spec_ghr','committed_ghr'):
                text = replace_once(text, f'logic [PHT_IDX-1:0] {name};', f'logic [HISTORY_BITS-1:0] {name};')
            for pc,ghr in (('pc_if','spec_ghr'),('update_pc','ghr_checkpoint_in')):
                text = replace_once(text, f'{pc}[PHT_IDX+1:2] ^ {ghr}', f'{pc}[PHT_IDX+1:2] ^ {{{{(PHT_IDX-HISTORY_BITS){{1\'b0}}}}, {ghr}}}')
            if text.count('[PHT_IDX-2:0]') != 3:
                raise RuntimeError('Unexpected SGF history shifts')
            text = text.replace('[PHT_IDX-2:0]','[HISTORY_BITS-2:0]')
    elif '_sgf_top.sv' in path.name:
        text,n = re.subn(r'logic \[5:0\](\s+\w+_ghr_checkpoint;)',rf'logic [{h-1}:0]\1',text)
        if n != 4:
            raise RuntimeError(f'Unexpected checkpoint declaration count {path}: {n}')
        # Only history reset values and the unused history recovery port change width.
        text,n = re.subn(r'(\w+_ghr_checkpoint <= )6\'b0',lambda m: m.group(1)+f"{h}'b0",text)
        if n != 6:
            raise RuntimeError(f'Unexpected checkpoint reset count {path}: {n}')
        text = replace_once(text, '.flush_ghr      (6\'b0)', f'.flush_ghr      ({h}\'b0)')
    return text

def checked(command, cwd, log, timeout=None):
    try:
        result = subprocess.run(command,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        log.write_text((exc.stdout or b'').decode() if isinstance(exc.stdout,bytes) else (exc.stdout or ''))
        raise RuntimeError(f'Timeout: {command[0]} (see {log})') from exc
    log.write_text(result.stdout)
    if result.returncode:
        raise RuntimeError(f'Failed ({result.returncode}): {command[0]} (see {log})')
    return result.stdout

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--prepare-only',action='store_true')
    parser.add_argument('--configs',nargs='+')
    parser.add_argument('--stages',nargs='+',type=int,default=[6,7,8])
    parser.add_argument('--max-cycles',type=int,default=50_000_000)
    parser.add_argument('--timeout',type=int,default=900)
    args=parser.parse_args()
    configs=configurations()
    if args.configs:
        unknown=set(args.configs)-{c['key'] for c in configs}
        if unknown: raise RuntimeError(f'Unknown configurations: {unknown}')
        configs=[c for c in configs if c['key'] in args.configs]
    if set(args.stages)-{6,7,8}: raise RuntimeError('Unsupported stages')
    variants=[evaluation.variant(s,d) for s in args.stages for d in ('baseline','sgf')]
    benches=evaluation.benchmarks()
    sources=sorted(set(p for v in variants for p in v.sources)|{evaluation.TB})
    before={str(p.relative_to(ROOT)):digest(p) for p in sources}
    images={str(p.relative_to(ROOT)):digest(p) for bench in benches for p in (bench.program,bench.data) if p}
    identity={'sources':before,'images':images,'runner_sha256':digest(Path(__file__)),'configs':configs,'stages':args.stages,'max_cycles':args.max_cycles}
    identity_hash=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    manifest_path=STUDY/'manifest.json'
    old=json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    reusable=args.resume and old.get('identity_sha256')==identity_hash
    if args.resume and old and not reusable:
        print('Source/config identity changed: cached results will not be reused.',flush=True)
    manifest=dict(identity,identity_sha256=identity_hash,benchmark_names=[b.name for b in benches],configuration_count=len(configs),simulation_count=len(configs)*len(variants)*len(benches))
    if not args.prepare_only:
        manifest['verilator_version']=subprocess.check_output(['verilator','--version'],text=True).strip()
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    snapshots={}
    for config in configs:
        directory=STUDY/'snapshots'/config['key']
        diffs=[]
        for path in sources:
            rel=path.relative_to(ROOT)
            target=directory/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            original=path.read_text()
            transformed=parameterize(path,original,config)
            target.write_text(transformed)
            if original!=transformed:
                diffs.extend(difflib.unified_diff(original.splitlines(True),transformed.splitlines(True),fromfile=str(rel),tofile=f'{config["key"]}/{rel}'))
        (directory/'snapshot.diff').write_text(''.join(diffs))
        snapshots[config['key']]=directory
    if args.prepare_only:
        print(f'Prepared {len(configs)} configurations; {manifest["simulation_count"]} planned simulations.')
        return
    def cache_identity(config, variant):
        payload = dict(sources=before, images=images, runner_sha256=digest(Path(__file__)), config=config, stage=variant.stage, design=variant.design, max_cycles=args.max_cycles, verilator_version=manifest['verilator_version'])
        return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
    executables={}
    logs=STUDY/'logs'; logs.mkdir(exist_ok=True)
    for config in configs:
        for variant in variants:
            key=f'{config["key"]}_{variant.key}'
            build=STUDY/'build'/key
            build.mkdir(parents=True,exist_ok=True)
            executable=build/f'sim_{key}'
            success=build/'compile_identity.sha256'
            expected=cache_identity(config,variant)
            if not (args.resume and executable.exists() and success.exists() and success.read_text().strip()==expected):
                success.unlink(missing_ok=True)
                snapshot=snapshots[config['key']]
                command=['verilator','--binary','--timing','-Wno-fatal','-j','4','--top-module','sgf_evaluation_tb',f'-DDUT_MODULE={variant.top}','--Mdir',str(build),'-o',executable.name]+[str(snapshot/p.relative_to(ROOT)) for p in variant.sources]+[str(snapshot/evaluation.TB.relative_to(ROOT))]
                print(f'Compiling {key}',flush=True)
                checked(command,ROOT,logs/f'compile_{key}.log')
                success.write_text(expected+'\n')
            executables[key]=executable
    def simulate(config,variant,bench):
        key=f'{config["key"]}_{variant.key}'
        run=STUDY/'runs'/key/bench.name
        run.mkdir(parents=True,exist_ok=True)
        log=logs/f'{key}_{bench.name}.log'
        metadata=log.with_suffix('.identity.sha256')
        expected=cache_identity(config,variant)
        output=log.read_text() if args.resume and log.exists() and metadata.exists() and metadata.read_text().strip()==expected else ''
        match=evaluation.RESULT_RE.search(output)
        if not match:
            (run/'program.hex').write_bytes(bench.program.read_bytes())
            command=[str(executables[key]),f'+MAX_CYCLES={args.max_cycles}']
            if bench.data: command.append(f'+DATA_HEX={bench.data.resolve()}')
            metadata.unlink(missing_ok=True)
            output=checked(command,run,log,args.timeout)
            match=evaluation.RESULT_RE.search(output)
        if not match: raise RuntimeError(f'No RESULT: {log}')
        metadata.write_text(expected+'\n')
        cycles,ins,branches,misses=map(int,match.groups()[:4])
        if not ins or not branches: raise RuntimeError(f'Invalid counters: {log}')
        return dict(config,stage=variant.stage,design=variant.design,benchmark=bench.name,cycles=cycles,instructions=ins,branches=branches,mispredictions=misses,checksum=f'0x{int(match.group(5),16):08x}',cpi=cycles/ins,mpki=1000*misses/ins,mispredict_rate=100*misses/branches,simulator='verilator')
    tasks=[(c,v,b) for c in configs for v in variants for b in benches]
    rows=[]
    with ThreadPoolExecutor(max_workers=min(4,max(1,args.jobs))) as pool:
        futures=[pool.submit(simulate,*task) for task in tasks]
        for i,future in enumerate(as_completed(futures),1):
            row=future.result(); rows.append(row)
            print(f'[{i}/{len(tasks)}] {row["key"]} {row["stage"]} {row["design"]} {row["benchmark"]}',flush=True)
    rows.sort(key=lambda r:(r['key'],r['stage'],r['benchmark'],r['design']))
    (STUDY/'raw_results.json').write_text(json.dumps(rows,indent=2)+'\n')
    grouped={(r['key'],r['stage'],r['benchmark'],r['design']):r for r in rows}
    errors=[]
    current='p64_h6_b32'
    for row in rows:
        base=grouped[(row['key'],row['stage'],row['benchmark'],'baseline')]
        sgf=grouped[(row['key'],row['stage'],row['benchmark'],'sgf')]
        native=grouped.get((current,row['stage'],row['benchmark'],row['design']))
        if native is None: raise RuntimeError('Include current p64_h6_b32 configuration to validate/report')
        for field in ('instructions','branches','checksum'):
            if row[field]!=base[field] or row[field]!=native[field]: errors.append(f'{row["key"]} {row["stage"]} {row["benchmark"]} {row["design"]}: {field} mismatch')
        row['matched_sgf_speedup']=base['cycles']/sgf['cycles']
        row['speedup_over_current_same_design']=native['cycles']/row['cycles']
    old_results=ROOT/'results_new/results_verilator.csv'
    if old_results.exists():
        with old_results.open() as handle:
            canonical={(int(r['stage']),r['benchmark'],r['design']):r for r in csv.DictReader(handle)}
        for row in rows:
            if row['key']!=current: continue
            reference=canonical.get((row['stage'],row['benchmark'],row['design']))
            if reference is None: errors.append(f'Missing canonical current reference {row}') ; continue
            for field in ('cycles','instructions','branches','mispredictions'):
                if row[field]!=int(reference[field]): errors.append(f'Current reference {row["stage"]} {row["benchmark"]} {row["design"]}: {field} mismatch')
            if int(row['checksum'],16)!=int(reference['checksum'],16): errors.append('Current checksum reference mismatch')
    after={str(p.relative_to(ROOT)):digest(p) for p in sources}
    audit=dict(before=before,after=after,identical=before==after,validation_errors=errors,pairs_validated=len(rows)//2)
    (STUDY/'validation.json').write_text(json.dumps(audit,indent=2)+'\n')
    if before!=after: raise RuntimeError('Canonical source preservation audit failed')
    if errors: raise RuntimeError('\n'.join(errors))
    destination=ROOT/'results_new/parameter_sweep.csv'
    temporary=destination.with_suffix('.csv.tmp')
    with temporary.open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    os.replace(temporary,destination)
    print(f'PASS {len(rows)//2} matched pairs; source preservation audit passed. Wrote {destination}',flush=True)
if __name__=='__main__':
    main()
