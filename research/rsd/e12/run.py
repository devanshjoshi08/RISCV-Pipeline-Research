"""Run a fixed E12 grid. All simulator writes go to a fresh scratch directory."""
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGS = ('edn', 'matmult-int', 'statemate', 'sglib-combined', 'huffbench')
# 0 is native: one queued gshare update using prediction-time counter, two current tagged.
CASES = [('g10',0,0), ('tagged',0,0), ('g6',0,0), ('pc',0,0),
         ('g10',1,0), ('tagged',1,0), ('tagged',1,1), ('g10',2,0), ('tagged',2,1),
         ('g6',1,0), ('pc',1,0), ('g6',2,0), ('pc',2,0)]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def run(src, suite, dest, replay=False, holdout=False):
    if not replay:
        dest.mkdir()
    base = {(x['program'],x['predictor'],x['memory']):x
            for x in read(HERE.parent/'experiments/corrected/summary.csv')}
    references=HERE.parent/('holdout' if holdout else 'workloads')
    ref = {x['program']:x for x in read(references/'reference.csv')}
    refs = {x['program']:x for x in read(HERE/('branch_holdout.csv' if holdout else 'branch_reference.csv'))}
    if holdout:
        hashes = {r['program']:r['hex_sha256'] for r in read(references/'manifest.csv')}
        cases = [('g10',1,0),('tagged',1,1),('pc',1,0),('g6',1,0)]
        programs = tuple(hashes)
    else:
        cases, programs = CASES, PROGS
    proc = src/'Processor'

    def measure(job):
        p, pred, service, saved, sweep = job
        tag = int(pred == 'tagged')
        h = dict(g10=10, tagged=10, g6=6, pc=0)[pred]
        fresh = int(service == 1 and not tag)
        mode = 'sweep' if sweep else 'native'
        native = dict(sha256=hashes[p]) if holdout else base[p,pred,mode]
        d = dest/f'{p}_{pred}_{service}_{saved}_{sweep}'
        if not replay:
            d.mkdir()
            shutil.copyfile(suite/(p+'.hex'),d/'code.hex')
            args = [proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={h}',
                    f'+REREAD={fresh}',f'+SERVICE={service}',f'+PROVIDER={saved}',f'+TAGGED={tag}',
                    '+JUMP=0',f'+SWEEP={sweep}','+MAX_TEST_CYCLES=3000000',
                    '+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1']
            with (d/'sim.log').open('w') as stream:
                subprocess.run(args, cwd=proc/'Src', stdout=stream, stderr=subprocess.STDOUT, check=True)
        text = (d/'sim.log').read_text()
        digest = hashlib.sha256((d/'code.hex').read_bytes()).hexdigest()
        check(digest == native['sha256'], d)
        regs = [int(x,16) for x in (d/'reg.out.hex').read_text().split()]
        check(regs == [int(x,16) for x in ref[p]['x0_through_x31'].split()] + [0x1004] + [0]*32, d)
        for key in [f'E12 {service} {saved}', f'SETTING -1 455 {sweep}', 'JUMP 0',
                    f'PROBE bits {h} reread {fresh}', 'Simulation result: pc_goal']:
            check(key in text.splitlines(), (d, key))
        def vals(name):
            return list(map(int, next(x for x in text.splitlines() if x.startswith(name+' ')).split()[1:]))
        nums = {k:int(v) for k,v in re.findall(r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$',text,re.M)}
        r = dict(program=p,predictor=pred,memory=mode,service=service,saved_provider=saved,
                 cycles=nums['Elapsed cycles'], instructions=nums['Num of committed RISC-V-ops'],
                 branch_recoveries=nums['Num of branch prediction misses'],
                 decode_flushes=nums['Num of branch prediction misses detected on decode'],
                 memory_recoveries=nums['Num of memory dependency prediction misses'],
                 icache_miss_events=nums['Num of I$ misses'])
        for label, fields in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),
                              ('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),
                              ('TAGSTATS','tag tag_train tag_hits tag_alloc'),('ERASED','erases')]:
            r.update(zip(fields.split(), vals(label), strict=True))
        check(r['instructions']==int(ref[p]['instructions']) and r['tag']==tag, d)
        b = refs[p]
        check(b['sha256']==digest and int(b['conditional'])==r['conditional'], d)
        check(int(b['jal_before_goal'])+int(b['jalr_before_goal'])==r['jumps_before_goal'], d)
        check(r['unmatched']==0 and r['overflow']==0 and r['accepted']==r['serviced']+r['pending'], (d,r))
        check(not tag or r['tag_train']+r['provider_skipped']==r['serviced'], d)
        wr, diff, cross, queued = map(int, re.search(r'UPDATES (\d+) DIFF (\d+) CROSS (\d+) QUEUED (\d+)',text).groups())
        if not tag and service != 2:
            check(wr == r['serviced'] and queued+r['pending']==r['queued'], d)
            r.update(counter_diff=diff,threshold_diff=cross)
        else:
            r.update(counter_diff='',threshold_diff='')
        r['sha256']=digest
        if not service:
            for k in native.keys() & r.keys():
                check(str(r[k])==native[k],(d,k,r[k],native[k]))
        print(d.name,r['cycles'],r['direction_miss'],r['unmatched'],flush=True)
        return r

    jobs = [(p,*case,sweep) for sweep in (0,1) for case in cases for p in programs
            if not (holdout and sweep and case[0] in ('pc','g6'))]
    with ThreadPoolExecutor(int(os.getenv('JOBS','2'))) as pool:
        rows = list(pool.map(measure,jobs))
    for p in programs:
        check(len({(r['conditional'],r['jumps_before_goal']) for r in rows if r['program']==p})==1, p)
    with (dest/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    run(*(Path(a).resolve() for a in sys.argv[1:4]), replay='--read-existing' in sys.argv, holdout='--holdout' in sys.argv)
