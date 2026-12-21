"""Compare ordinary ct and cl memory learning at raw and P12. See divergence.md."""
import argparse
import csv
import hashlib
import sys
import tarfile
from collections import Counter
from pathlib import Path

TC = Path(__file__).resolve().parents[2]
TABLES = {'ct': 1, 'cl': 4}
ARMS = ('ct30', 'ct38', 'cl30', 'cl38')


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def archive(path, jobs):
    """Read only the requested regular files in one pass, never extract to disk."""
    data = {}
    with tarfile.open(path, 'r|xz') as tar:
        for item in tar:
            job, _, kind = item.name.partition('/')
            if job in jobs and kind in ('code.sha256', 'sim.log'):
                check(item.isfile() and item.size < 2**20 and item.name not in data, item.name)
                data[item.name] = tar.extractfile(item).read().decode()
    for job in sorted(jobs):
        yield job, data[job+'/sim.log'], data[job+'/code.sha256'].split()[0]


def scratch(path, jobs, partial):
    for job in sorted(jobs):
        log = path / job / 'sim.log'
        text = log.read_text() if log.is_file() else ''
        if partial and 'ERASED ' not in text:
            print('Pending', job, file=sys.stderr)
            continue
        yield job, text, hashlib.sha256((path/job/'code.hex').read_bytes()).hexdigest()


def parse(job, log, digest, ref, transfer):
    p, arm = job.rsplit('_', 1)
    lines = log.splitlines()
    def fields(name):
        return [line.split()[1:] for line in lines if line.startswith(name + ' ')]
    def one(name):
        matches = [s[len(name):].strip() for s in lines if s.startswith(name)]
        check(len(matches) == 1, (job, name))
        return matches[0]
    check(digest == ref['sha256'] and p == ref['program'], (job, 'image'))
    check('Assertion failed' not in log and '%Error' not in log, job)
    for label, expected in [('E22 ', f'{arm[2:]} {TABLES[arm[:2]]}'), ('SETTING ', '-1 455 0'),
                            ('MDMODE ', '0 PRESET -1 -1 -1 -1'), ('ERASED ', '0'),
                            ('Simulation result:', 'pc_goal')]:
        check(one(label) == expected, (job, label))
    cond, misses, _, jumps, _, unmatched = map(int, one('RETIRE_STATS ').split())
    accepted, serviced, pending, _, overflow, _, _, _ = map(int, one('SERVICE_STATS ').split())
    reads, writes = map(int, one('MODEL_EVENTS ').split())
    check(unmatched == overflow == 0 and accepted == serviced + pending and writes == serviced
          and reads > 0 and 0 <= misses <= cond, (job, 'service'))
    if transfer:
        check(one('EXIT_TRAIN ') == f'0 {writes} 0 0 0', job)
        check(jumps == int(ref['jal_before_goal']) + int(ref['jalr_before_goal']), job)
    else:
        check(not fields('EXIT_TRAIN') and not fields('EXIT_FALLBACK'), job)
    cycles = int(one('Elapsed cycles:'))
    inst = int(one('Num of committed RISC-V-ops:'))
    recoveries = int(one('Num of memory dependency prediction misses:'))
    values = dict(cycles=cycles, instructions=inst, conditional=cond, direction_miss=misses,
                  memory_recoveries=recoveries)
    for key, v in values.items():
        if key in ref:
            check(int(ref[key]) == v, (job, key))
    requests = [tuple(map(int, row)) for row in fields('REQUEST')]
    applied = [tuple(map(int, row)) for row in fields('APPLIED')]
    check(len(requests) <= 40 and applied == [(*r, 0) for r in requests], (job, 'writes'))
    check(fields('MD_EVENT') == [[str(c-1), 'index', str(i)] for c, n, i in requests[:20]],
          (job, 'event edge'))
    first = {}
    last_c = last_n = 0
    for c, n, i in requests:
        check(last_c < c <= cycles and last_n <= n <= inst and 0 <= i < 1024, (job, c, n, i))
        first.setdefault(i, (c, n))
        last_c, last_n = c, n
    capped = len(requests) == 40
    # A later unlogged cycle might have exactly the same committed count.
    limits = (last_c, last_n-1) if capped else (cycles, inst)
    return values, digest, first, limits, len(requests)


def paired(cohort, name, model, raw, p12):
    a, b = raw[0], p12[0]
    check(raw[1] == p12[1] and all(a[k] == b[k] for k in ('instructions', 'conditional')), name)
    x, y = raw[2], p12[2]
    limited = max(raw[4], p12[4]) == 40
    relation = 'unknown' if limited else ('equal' if x.keys() == y.keys() else 'different')
    def indices(values):
        return ' '.join(map(str, sorted(values)))
    def stamps(d):
        return ' '.join(f'{i}@{c}/{n}' for i, (c, n) in sorted(d.items()))
    row = dict(cohort=cohort, program=name, model=model, instructions=a['instructions'],
               raw_cycles=a['cycles'], p12_cycles=b['cycles'], delta_cycles=b['cycles']-a['cycles'],
               delta_direction_misses=b['direction_miss']-a['direction_miss'],
               raw_recoveries=a['memory_recoveries'], p12_recoveries=b['memory_recoveries'],
               raw_logged=raw[4], p12_logged=p12[4], raw_capped=int(raw[4] == 40),
               p12_capped=int(p12[4] == 40), final_sets=relation,
               raw_observed_only=indices(x.keys()-y.keys()), p12_observed_only=indices(y.keys()-x.keys()),
               raw_first=stamps(x), p12_first=stamps(y))
    for j, unit in enumerate(('cycle', 'committed')):
        limit = min(raw[3][j], p12[3][j])
        row['shared_'+unit+'_limit'] = limit
        # Earliest coordinate where the two cumulative sets are provably unequal.
        times = [min(u, v) for i in x.keys() | y.keys()
                 for u, v in [(x.get(i, (limit+1,)*2)[j], y.get(i, (limit+1,)*2)[j])]
                 if u != v and min(u, v) <= limit]
        row['first_different_'+unit] = min(times, default='')
    return row


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--scratch', type=Path, help='directory containing train_0_transfer')
    cli.add_argument('--partial', action='store_true', help='skip unfinished transfer pairs in scratch')
    args = cli.parse_args()
    check(not args.partial or args.scratch, '--partial requires --scratch')
    rows, seen = [], set()
    for cohort, size in [('dev', 18), ('eight', 8), ('new', 11), ('transfer', 8)]:
        runs = {}
        transfer = cohort == 'transfer'
        if transfer:
            with (TC/'transfer/branches.csv').open() as f:
                refs = {r['program']+'_'+arm: r for r in csv.DictReader(f) for arm in ARMS}
            inputs = (scratch(args.scratch/'train_0_transfer', refs, args.partial) if args.scratch else
                      archive(TC/'admission/train_0_transfer.tar.xz', refs))
            for job, log, digest in inputs:
                runs[job] = parse(job, log, digest, refs[job], True)
            names = {r['program'] for r in refs.values()}
        else:
            names = set()
            for label in (cohort, 'extra_'+cohort):
                refs = {}
                with (TC/'run'/(label+'.csv')).open() as f:
                    for r in csv.DictReader(f):
                        arm = r['model'] + r['mode']
                        if arm not in ARMS:
                            continue
                        job = r['program'] + '_' + arm
                        check(job not in refs and job not in runs and r['sweep'] == '0', job)
                        refs[job] = r
                        names.add(r['program'])
                for job, log, digest in archive(TC/'run'/(label+'.tar.xz'), refs):
                    runs[job] = parse(job, log, digest, refs[job], False)
        check(len(names) == size and not names & seen, cohort)
        seen.update(names)
        for p in sorted(names):
            available = [runs[p+'_'+arm] for arm in ARMS if p+'_'+arm in runs]
            check(len({(r[1], r[0]['instructions'], r[0]['conditional']) for r in available}) <= 1, p)
            for m in TABLES:
                jobs = [f'{p}_{m}{i}' for i in (30, 38)]
                if transfer and args.partial and not all(k in runs for k in jobs):
                    continue
                rows.append(paired(cohort, p, m, *(runs[k] for k in jobs)))
    check(args.partial or len(rows) == 90, 'incomplete grid')
    for m in TABLES:
        subset = [r for r in rows if r['model'] == m]
        print(m, 'pairs', len(subset), dict(Counter(r['final_sets'] for r in subset)),
              'divergent by committed count', sum(r['first_different_committed'] != '' for r in subset),
              'by cycle', sum(r['first_different_cycle'] != '' for r in subset), file=sys.stderr)
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
    out.writeheader()
    out.writerows(rows)


if __name__ == '__main__':
    main()
