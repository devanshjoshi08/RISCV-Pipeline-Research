"""Package RTL evidence once, then recheck the archive and paired attribution offline."""
import argparse
from collections import Counter, defaultdict, deque
import csv
from hashlib import sha256
import itertools
from pathlib import Path
import re
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TRANSFER = HERE.parent
TC = TRANSFER.parent
sys.path[:0] = [str(TC/'audit'), str(TC.parent/'discovery')]
import verify
import records

MODES = ('ct30', 'ct38')
PHASES = ('boot', 'setup_and_driver', 'kernel', 'finish')
FIELDS = ('conditional', 'raw', 'p12', 'corrected', 'regressed')
FOCUS = ('gsm_dec', 8244)  # Post hoc, largest absolute site difference.
CSV = HERE/'rtltransfer.csv'
TAR = HERE/'rtltransfer.tar.xz'


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def table(name):
    src = verify.read_csv(TRANSFER/(name+'.csv'))
    by_program = {r['program']: r for r in src}
    assert len(src) == len(by_program)
    return by_program


def references():
    b, r, m, a = [table(n) for n in ('branches', 'reference', 'manifest', 'audit')]
    accepted = [p for p, entry in table('attempts').items() if entry['status'] == 'PASS']
    assert list(b) == list(r) == list(m) == list(a) == accepted
    assert len(b) == len({row['sha256'] for row in b.values()}) == 8
    ref = {}
    for p in b:
        assert b[p]['sha256'] == m[p]['hex_sha256']
        assert r[p]['instructions'] == m[p]['instructions'] == b[p]['instructions']
        for k in ('instructions', 'conditional', 'jal_before_goal', 'jalr_before_goal'):
            assert b[p][k] == a[p][k]
        regs = [int(v, 16) for v in r[p]['x0_through_x31'].split()]
        assert len(regs) == 32 and regs[0] == 0
        assert regs[10] == int(r[p]['a0'], 16) == 0x600d0001 and int(r[p]['corrupt_a0'], 16) == 0
        ref[p] = (regs + [0x1004] + [0]*32, b[p])
    return ref, a


def regenerate(batch, coverage):
    # Rebuild the byte mask with the independent C reference checker. No RSD run.
    sys.path.insert(0, str(TC/'unseen'))
    import audit
    m, r, b = [table(k) for k in ('manifest', 'reference', 'branches')]
    out = []
    with tempfile.TemporaryDirectory() as scratch:
        dest = Path(scratch)
        exe = dest/'rv32'
        audit.compile_checker(exe)
        for p, expected in coverage.items():
            row = audit.check(batch, exe, dest/'trace', p, m[p], r[p], b[p], dest)
            verify.same({k: str(v) for k,v in row.items()}, expected, p)
            mask = (dest/(p+'.phase')).read_bytes()
            encoded = ' '.join(f'{k}:{sum(1 for _ in values)}' for k,values in itertools.groupby(mask))
            out.append(dict(program=p, mask_sha256=sha256(mask).hexdigest(), runs=encoded))
    return out


def decode(records, coverage):
    assert [r['program'] for r in records] == list(coverage)
    masks = {}
    for row in records:
        program = row['program']
        expected = coverage[program]
        runs = row['runs'].split()
        assert all(re.fullmatch(r'[0-3]:[1-9][0-9]*', run) for run in runs)
        mask = b''.join(bytes([int(run[0])])*int(run[2:]) for run in runs)
        assert sha256(mask).hexdigest() == row['mask_sha256']
        assert len(mask) == int(expected['conditional'])
        for i, k in enumerate(PHASES):
            assert mask.count(i) == int(expected[k+'_cond'])
        assert mask.startswith(bytes([0])*int(expected['boot_cond']))
        assert mask.endswith(bytes([3])*int(expected['finish_cond']))
        assert sum(k[0]=='2' for k in runs) == int(expected['kernel_calls'])
        masks[program] = mask
    return masks


def stats(name, phase, values, **extras):
    total, raw, p12, fixed, lost = values
    assert p12 - raw == lost - fixed and fixed + lost <= total
    return dict(program=name, interval=phase, **extras, **dict(zip(FIELDS, values, strict=True)),
                difference=p12-raw)


def words(pairs):
    out = []
    for (a, b, x, z, y), n in pairs.most_common():
        # Newest bit is at the right. Build the candidate 30-bit tiling.
        motif = f'{b & 4095:012b}'
        pattern = int((motif*3)[-30:], 2)
        diff = pattern ^ b
        if diff & ((1 << 22)-1):
            kind = 'ordinary'
        elif diff & (1 << 29):
            kind = 'marker'
        elif not diff:
            kind = 'saturated'
        else:
            kind = 'active'
        period = age = 0
        if kind == 'active':
            period = next(p for p in (1,2,3,4,6,12) if motif == motif[-p:]*(12//p))
            age = 157 - (diff >> 22)
            assert 30 <= age < 157
        out.append(dict(program=FOCUS[0], pc=FOCUS[1], count=n, raw_word=a, p12_word=b,
                        raw_prediction=int(x), p12_prediction=int(z), actual=int(y), kind=kind,
                        period=period, age=age, decoded29_equal=int(not (((pattern if kind=='active' else b)^a) & ((1<<29)-1)))))
    return out


def summarize(archive, rows, refs, coverage, masks):
    jobs = verify.jobs(refs, MODES)
    assert list(map(verify.key, rows)) == jobs
    claims = dict(zip(jobs, rows, strict=True))
    phases, sites = [], []
    pairs = Counter()
    triples = 0
    all_counts = [[0]*len(FIELDS) for _ in PHASES]
    with verify.archive(archive) as load:
        for p in refs:
            events = []
            for suffix in MODES:
                job = p+'_'+suffix
                raw = load(job)
                actual, _, stream = verify.parse(job, raw, refs, True)
                verify.same(actual, claims[job], job)
                assert stream == coverage[p]['pc_outcome_sha256'], job
                events.append(re.finditer(rb'^SITE (\d+) (\d+) ([01]) ([01])$', raw[-1], re.M))
            counts = defaultdict(lambda: [0]*len(FIELDS))
            recent = deque(maxlen=12)
            for left, right, phase in zip(*events, masks[p], strict=True):
                pc, a, x, y = left.groups()
                pc2, b, z, y2 = right.groups()
                assert pc == pc2 and y == y2
                if p == FOCUS[0]:
                    # Post-hoc check ordered by retired conditional ordinal.
                    site = (int(pc), int(a), int(b), int(y))
                    if site[0] == FOCUS[1]:
                        pairs[site[1], site[2], x, z, y] += 1
                        if site[1:3] == (528349151, 83752927):
                            assert recent[-12] == (8244, 528349151, 33421279, 0)
                            assert recent[-6] == (8244, 528349151, 41809887, 0)
                            triples += 1
                    recent.append(site)
                hit = counts[phase, int(pc)]
                hit[0] += 1
                hit[1] += x != y
                hit[2] += z != y
                hit[3] += x != y and z == y
                hit[4] += x == y and z != y
            blocks = [[0]*len(FIELDS) for _ in PHASES]
            for (phase, pc), values in sorted(counts.items()):
                sites.append(stats(p, PHASES[phase], values, pc=pc))
                for k,v in enumerate(values):
                    blocks[phase][k] += v
                    all_counts[phase][k] += v
            for i, block in enumerate(blocks):
                assert block[0] == int(coverage[p][PHASES[i]+'_cond'])
                phases.append(stats(p, PHASES[i], block))
            summed = [sum(group) for group in zip(*blocks, strict=True)]
            for i, suffix in enumerate(MODES):
                assert summed[1+i] == int(claims[p+'_'+suffix]['direction_miss'])
            phases.append(stats(p, 'whole', summed))
    for name, block in zip(PHASES, all_counts, strict=True):
        phases.append(stats('ALL', name, block))
    phases.append(stats('ALL', 'whole', [sum(v) for v in zip(*all_counts, strict=True)]))
    strongest = max(sites, key=lambda r: abs(r['difference']))
    assert (strongest['program'], strongest['pc']) == FOCUS
    assert sum(pairs.values()) == strongest['conditional']
    assert triples == 3047
    return phases, sites, words(pairs)


def check_table(path, derived, save):
    if save:
        write(path, derived)
    source = verify.read_csv(path)
    for a, b in zip(source, derived, strict=True):
        verify.same(a, {k:str(v) for k,v in b.items()}, a.get('program', a.get('omitted')))


def sensitivity(refs, phases, rows):
    delta = {(r['program'], r['interval']): r['difference'] for r in phases}
    n = {(r['program'], r['interval']): r['conditional'] for r in phases}
    cycles = {(r['program'], r['mode']): int(r['cycles']) for r in rows}
    results = []
    for omission in ['none', *refs]:
        keep = [p for p in refs if p != omission]
        rec = dict(omitted=omission, retained=len(keep))
        for part in ('whole', 'kernel'):
            rec[part+'_difference'] = sum(delta[p, part] for p in keep)
            per_k = sum(1000*delta[p, part]/n[p, part] for p in keep)/len(keep)
            rec[part+'_mean_per_1000'] = f'{per_k:.6f}'
        rec['outside_kernel_difference'] = rec['whole_difference'] - rec['kernel_difference']
        rec['cycle_difference'] = sum(cycles[p, '38'] - cycles[p, '30'] for p in keep)
        mean = sum(100*(cycles[p, '38'] - cycles[p, '30'])/cycles[p, '30'] for p in keep)/len(keep)
        rec['mean_cycle_change_pct'] = f'{mean:.6f}'
        results.append(rec)
    return results


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record', type=Path, help='Completed RTL job directory containing summary.csv')
    ap.add_argument('--batch', type=Path, help='Regenerate phase masks and compare against reference binaries')
    a = ap.parse_args()
    refs, coverage = references()
    if a.record:
        assert a.batch, 'Supply --batch when archiving'
        rows = verify.read_csv(a.record/'summary.csv')
        expected = verify.jobs(refs, MODES)
        assert list(map(verify.key, rows)) == expected
        assert {p.parent.name for p in a.record.glob('*/sim.log')} == set(expected)
        records.make(TAR, dict(zip(expected, rows, strict=True)), a.record)
        shutil.copyfile(a.record/'summary.csv', CSV)
    mask_path = HERE/'masks.csv'
    if a.batch:
        check_table(mask_path, regenerate(a.batch, coverage), a.record)
    masks = decode(verify.read_csv(mask_path), coverage)
    rows = verify.read_csv(CSV)
    phases, sites, focus = summarize(TAR, rows, refs, coverage, masks)
    check_table(HERE/'phases.csv', phases, a.record)
    check_table(HERE/'sites.csv', sites, a.record)
    check_table(HERE/'focus.csv', focus, a.record)
    check_table(HERE/'sensitivity.csv', sensitivity(refs, phases, rows), a.record)
    print('Verified', len(rows), 'jobs,', sum(int(r['reads']) for r in rows), 'RTL lane checks and',
          sum(int(r['conditional']) for r in rows), 'retired conditional predictions.')
    for r in phases[-5:]:
        print(r['interval'], *(r[k] for k in FIELDS), r['difference'])


if __name__ == '__main__':
    main()
