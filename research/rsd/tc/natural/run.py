"""Replay real patterns, verify the reference predictions and tabulate exit events."""
from collections import Counter, defaultdict
import argparse
import csv
import hashlib
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TC = HERE.parent


def build(tmp):
    # Reuse the predictor with an independent expression for each column map.
    src = (TC.parent / 'compact/tage.hpp').read_text()
    needle = 'const U32 folded ='
    assert src.count(needle) == 1
    header = (src.replace('RSD_COMPACT_TAGE_HPP', 'NATURAL_VARIANTS_HPP')
                 .replace('CompactTage', 'Variant')
                 .replace('struct Variant {', 'template<unsigned F> struct Variant {')
                 .replace(needle, needle + ' L==30 ? ::fold(h,F) :'))
    (tmp / 'variants.hpp').write_text(header)
    subprocess.run(['c++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-O3', '-I', tmp,
                    HERE / 'scan.cpp', '-o', tmp / 'scan'], check=True)


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def dump(path, data):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def execute(tmp, inputs):
    argv = [f'{g}={p}' for g, files in inputs.items() for p in files]
    with (tmp / 'inputs.csv').open('w') as f:
        subprocess.run([tmp / 'scan', tmp / 'events.csv', *argv], stdout=f, check=True)
    return tuple([{k: v if k in ('group', 'input') else int(v) for k, v in r.items()}
                  for r in rows(tmp / path)] for path in ('inputs.csv', 'events.csv'))


def synthetic(tmp):
    # Include every predicted one-bit collision and both endpoints of the range.
    trials = []
    for n in (29, 30, 31, 93, 125, 141, 155, 156, 157, 158):
        trials.extend([(n, 1, False, bit) for bit in (0, 1)])
    for p in (2, 3, 4, 6, 12):
        trials.extend([(95, p, split, 1) for split in (True, False)])
    streams = []
    for t, (n, p, split, bit) in enumerate(trials):
        path = tmp / f'{t}.br'
        streams.append(path)
        with path.open('wb') as f:
            for i in range(8 * (n + 1)):
                j = i % (n + 1)
                pc = 0x2000 + (4 * (j % p) if split else 0)
                y = (bit ^ (j % p != 0)) ^ (j == n)
                f.write(struct.pack('<IIB', pc, i+1, y))
    files, observations = execute(tmp, {'test': streams})
    expected = {93: (1 << 14) | 1, 125: 1 << 13, 141: 1 << 12, 155: 1 << 9, 156: 1 << 8}
    for t, (n, p, split, _) in enumerate(trials):
        selected = [e for e in observations if e['input'] == str(t)]
        if n < 30 or n > 157:
            assert not selected and bool(files[t]['beyond157']) == (n > 157)
            continue
        final = selected[-1]
        assert final['n'] == n and final['p'] == p and final['strict']
        assert final['single_pc'] != split and final['split_pc'] == split
        assert final['twin'] == (n >= 30 + p) == bool(final['lag_p'])
        assert final['special_mask'] == expected.get(n, 0)
        assert not final['wire6'] and not final['mix5']


def check_rv(traces):
    import re
    import tarfile
    # The older RV files use instruction ordinals. Compare the ordered PC and
    # direction independently of these ordinals to the archived RTL run.
    hashes = {r['program']: r['pc_outcome_sha256'] for r in rows(TC / 'unseen/audit.csv')}
    assert len(hashes) == 11
    for cohort in ('rtldev', 'rtleight'):
        with tarfile.open(TC / 'run' / (cohort + '.tar.xz'), 'r|xz') as src:
            for member in src:
                if member.name.endswith('_ct38/sim.log'):
                    program = member.name.split('/')[0][:-5]
                    h = hashlib.sha256()
                    for a, y in re.findall(rb'^SITE (\d+) \d+ [01] ([01])$',
                                           src.extractfile(member).read(), re.M):
                        h.update(a + b' ' + y + b'\n')
                    assert program not in hashes
                    hashes[program] = h.hexdigest()
    assert len(hashes) == len(traces) == 37
    for path in traces:
        h = hashlib.sha256()
        for pc, _, y in struct.iter_unpack('<IIB', path.read_bytes()):
            h.update(f'{pc} {y}\n'.encode())
        assert hashes.pop(path.stem) == h.hexdigest(), path
    assert not hashes


def verify(inputs, files):
    check_rv(inputs['rv'] + inputs['new'])
    manifest = {row['program']: row for row in rows(TC / 'regions/manifest.csv')}
    for g, paths in inputs.items():
        observed = {r['input']: r for r in files if r['group'] == g}
        assert len(observed) == len(paths) == dict(rv=26, new=11, x86=57)[g]
        for folder, fields in [('rotation', ('raw', 'p12')),
                               ('parity/wire6', ('wire6',)), ('parity/mix5', ('mix5',))]:
            ref = [r for r in rows(TC / folder / (g + '.csv')) if r['rotation'] == '0']
            assert len(ref) == len(observed) and {r['program'] for r in ref} == set(observed)
            for row in ref:
                actual = observed[row['program']]
                assert actual['measured'] == int(row['branches'])
                for field in fields:
                    assert actual[field] == int(row['raw' if field == 'raw' else 'p12'])
        for path in paths:
            entry = observed[path.stem]
            entry['br_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
            assert (entry['warm'] + entry['measured']) * 9 == path.stat().st_size
            if g == 'x86':
                ref = manifest.pop(path.stem)
                assert entry['br_sha256'] == ref['br_sha256']
                assert entry['warm'] == int(ref['warmup'])
                assert entry['warm'] + entry['measured'] == int(ref['conditionals'])
            else:
                assert not entry['warm']
    assert not manifest


def program(r):
    return r['input'].rsplit('-', 1)[0] if r['group'] == 'x86' else r['input']


def totals(files):
    return {'inputs': len(files), **{k: sum(r[k] for r in files) for k in files[0]
                                   if k not in ('group', 'input', 'br_sha256')}}


def counts(events):
    out = dict(exits=len(events))
    for field in ('twin', 'intact', 'lag_p', 'lag_12', 'last12', 'warm_twin', 'stationary',
                  'single_pc', 'split_pc', 'strict', 'fold', 'aligned', 'wire6', 'mix5',
                  'special_mask', 'any_mask', 'raw_miss', 'p12_miss', 'wire6_miss', 'mix5_miss'):
        label = 'collision_' + field if field in ('wire6', 'mix5') else field
        if field.endswith('_mask'):
            label = field[:-5] + '_witness'
        out[label] = sum(bool(e[field]) for e in events)
    out['aligned_length'] = sum((e['n'] + 1) % e['p'] == 0 for e in events)
    for label, predicate in [('twin', lambda e: True), ('stationary_twin', lambda e: e['stationary']),
                             ('p_gt2_twin', lambda e: e['p'] > 2)]:
        chosen = [e for e in events if e['twin'] and predicate(e)]
        out[label] = len(chosen)
        for arm in ('raw', 'p12'):
            out[label + '_' + arm] = sum(e[arm + '_miss'] for e in chosen)
    out['twin_fixed'] = sum(e['twin'] and e['raw_miss'] and not e['p12_miss'] for e in events)
    out['twin_lost'] = sum(e['twin'] and e['p12_miss'] and not e['raw_miss'] for e in events)
    assert out['twin_fixed'] - out['twin_lost'] == out['twin_raw'] - out['twin_p12']
    return out


def tables(output, files, events):
    dump(output / 'inputs.csv', files)
    group_rows, period_rows, length_rows, prog_rows, site_rows = [], [], [], [], []
    for g in ('rv', 'new', 'x86'):
        group = [r for r in files if r['group'] == g]
        obs = [r for r in events if r['group'] == g]
        by_input = Counter(e['input'] for e in obs)
        assert all(by_input[r['input']] == r['break30plus'] - r['beyond157'] for r in group)
        group_rows.append(dict(group=g, **totals(group), **counts(obs)))
        for p in (1, 2, 3, 4, 6, 12):
            period_rows.append(dict(group=g, p=p, **counts([e for e in obs if e['p'] == p])))
        for n in range(30, 158):
            length_rows.append(dict(group=g, n=n, **counts([e for e in obs if e['n'] == n])))
        for name in sorted({program(r) for r in group}):
            part = [r for r in group if program(r) == name]
            subset = [r for r in obs if program(r) == name]
            prog_rows.append(dict(group=g, program=name, **totals(part), **counts(subset)))
            sites = defaultdict(list)
            for e in subset:
                if e['twin']:
                    sites[e['pc']].append(e)
            for pc, entries in sorted(sites.items()):
                site_rows.append(dict(group=g, program=name, pc=pc, twins=len(entries),
                                      raw=sum(e['raw_miss'] for e in entries),
                                      p12=sum(e['p12_miss'] for e in entries),
                                      p_gt2=sum(e['p'] > 2 for e in entries)))
    dump(output / 'summary.csv', group_rows)
    dump(output / 'periods.csv', period_rows)
    dump(output / 'lengths.csv', length_rows)
    dump(output / 'programs.csv', prog_rows)
    dump(output / 'sites.csv', site_rows)
    # Summarize rare cases, retaining no ordered trace or outcome history.
    fields = 'group input pc p n twin stationary fold aligned wire6 mix5 special_mask any_mask'.split()
    rare = defaultdict(list)
    for e in events:
        if e['n'] == 156 or e['fold'] or e['wire6'] or e['mix5'] or e['any_mask']:
            rare[tuple(e[k] for k in fields)].append(e)
    dump(output / 'collisions.csv', [
        {**dict(zip(fields, k)), 'exits': len(v),
         **{arm: sum(e[arm] for e in v) for arm in ('raw_miss', 'p12_miss', 'wire6_miss', 'mix5_miss')}}
        for k, v in sorted(rare.items())])


def paired_rsd(output, files, events):
    # Use the closest measured raw twin if the exit has several.
    import re
    import tarfile
    reference = {r['program']: r for r in rows(TC / 'unseen/audit.csv')}
    expected = {(r['program'], r['mode']): int(r['direction_miss'])
                for r in rows(TC / 'run/rtlnew.csv')}
    table = []
    with tarfile.open(TC / 'run/rtlnew.tar.xz', 'r|xz') as src:
        for member in src:
            if not member.name.endswith('/sim.log'):
                continue
            name, mode = member.name.split('/')[0].rsplit('_ct', 1)
            row = next(r for r in files if r['group'] == 'new' and r['input'] == name)
            sites = []
            h = hashlib.sha256()
            for pc, word, pred, y in re.findall(rb'^SITE (\d+) (\d+) ([01]) ([01])$',
                                               src.extractfile(member).read(), re.M):
                h.update(pc + b' ' + y + b'\n')
                sites.append((int(pc), int(word), pred != y, y))
            assert h.hexdigest() == reference[name]['pc_outcome_sha256']
            assert len(sites) == row['measured']
            assert sum(s[2] for s in sites) == expected.pop((name, mode))
            if mode == '30':
                partner, raw = name, sites
                continue
            assert mode == '38' and partner == name
            exits = [e for e in events if e['group'] == 'new' and e['input'] == name]
            assert len(exits) == len({e['ordinal'] for e in exits})
            clean = [0]
            for _, _, _, y in raw:
                clean.append(((clean[-1] << 1) | (y == b'1')) & 0x3fffffff)
            parts = []
            for kind in ('twin', 'other_exit', 'rest'):
                c = Counter(dict(count=0, trace_raw=0, trace_p12=0, rsd_raw=0, rsd_p12=0,
                                 raw_equal=0, p12_distinct=0, separated=0, exact_words=0,
                                 any_raw_equal=0, any_separated=0, separated_raw=0, separated_p12=0))
                if kind == 'rest':
                    for field, total in [('count', row['measured']), ('trace_raw', row['raw']),
                                         ('trace_p12', row['p12']), ('rsd_raw', sum(s[2] for s in raw)),
                                         ('rsd_p12', sum(s[2] for s in sites))]:
                        c[field] = total - sum(r[field] for r in parts)
                        assert c[field] >= 0
                else:
                    for e in exits:
                        if bool(e['twin']) != (kind == 'twin'):
                            continue
                        i, lag = e['ordinal'], e['lag']
                        assert e['pc'] == raw[i][0] == sites[i][0]
                        assert clean[i] == e['raw_word']
                        twins = [j for j in range(i-e['n'], i) if clean[j] == clean[i]
                                 and raw[j][0] == e['pc'] and raw[j][3] != raw[i][3]]
                        assert bool(twins) == bool(e['twin'])
                        c.update(count=1, trace_raw=e['raw_miss'], trace_p12=e['p12_miss'],
                                 rsd_raw=raw[i][2], rsd_p12=sites[i][2])
                        if kind == 'twin':
                            assert 0 < lag <= 12 and i - lag == twins[-1]
                            j = i - lag
                            same = raw[i][1] == raw[j][1]
                            distinct = sites[i][1] != sites[j][1]
                            exact = (same and raw[i][1] == e['raw_word'] and
                                     sites[i][1] == e['p12_word'] and sites[j][1] == e['earlier_word'])
                            equal = [k for k in twins if raw[i][1] == raw[k][1]]
                            separated = any(sites[i][1] != sites[k][1] for k in equal)
                            c.update(raw_equal=same, p12_distinct=distinct,
                                     separated=same and distinct, exact_words=exact,
                                     any_raw_equal=bool(equal), any_separated=separated,
                                     separated_raw=separated and raw[i][2],
                                     separated_p12=separated and sites[i][2])
                parts.append(dict(program=name, subset=kind, **c))
            table.extend(parts)
            partner = None
    assert not expected and not partner and len(table) == 33
    for kind in ('twin', 'other_exit', 'rest'):
        totals = {k: sum(r[k] for r in table if r['subset'] == kind)
                  for k in list(table[0])[2:]}
        table.append(dict(program='ALL', subset=kind, **totals))
    dump(output / 'rsd.csv', table)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    for arg in ('rv_root', 'new_dir', 'x86_dir', 'output'):
        args.add_argument(arg, type=Path)
    a = args.parse_args()
    inputs = {'rv': [p for d in ('trace0', 'exttrace', 'trace-unseen')
                     for p in sorted((a.rv_root / d).glob('*.br'))],
              'new': sorted(a.new_dir.glob('*.br')), 'x86': sorted(a.x86_dir.glob('*.br'))}
    with TemporaryDirectory() as d:
        tmp = Path(d)
        build(tmp)
        synthetic(tmp)
        files, events = execute(tmp, inputs)
        verify(inputs, files)
        a.output.mkdir()
        tables(a.output, files, events)
        paired_rsd(a.output, files, events)
    print(f'Verified {len(files)} streams, {len(events)} eligible exits and 30 synthetic controls.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
