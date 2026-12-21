"""Audit the SoomRV logs independently of scoring. See README for the output schema."""
from argparse import ArgumentParser
import csv
from pathlib import Path
import re
import sys
import tarfile
from build import HERE, table
from verify import check

if not __debug__:
    raise RuntimeError('Enable checks')
MODES = {'raw': (0, 0, 0), 'long': (1, 0, 0), 'projection': (0, 1, 1), 'joint': (1, 0, 1)}
HEADERS = ('TC_HISTORY W=64 K=56 P=12 enabled=', 'TC_LOCAL cap=63 enabled=',
           'TC_SHORT W=32 K=24 P=12 enabled=')
OBS = 'cycles first retired count cond errors targets redirects memory ordering branch'.split()
GSM = ('gsm_dec', 8244)


def loadlogs(root, anchors, partial, programs):
    modes = ('native',) if anchors else MODES
    expected = {f'{p}_{mode}.log' for mode in modes for p in programs}
    if root:
        folder = root / ('anchors' if anchors else 'grid')
        logs = {f.name: f.read_bytes() for f in folder.glob('*.log')}
    else:
        path = HERE.parent/'core'/('native.tar.xz' if anchors else 'sim.tar.xz')
        logs = {}
        with tarfile.open(path, 'r|xz') as src:
            for item in src:
                assert item.isfile() and item.name in expected and item.name not in logs, item.name
                assert 0 < item.size < 2**20, item.name
                logs[item.name] = src.extractfile(item).read()
    assert logs.keys() <= expected, logs.keys() - expected
    if not partial:
        assert logs.keys() == expected, expected - logs.keys()
    for filename, buf in logs.items():
        if partial and not buf:
            continue
        p, mode = filename[:-4].rsplit('_', 1)
        yield p, mode, buf.decode('ascii').splitlines()


def values(line, label, fields):
    parts = line.split()
    assert parts[0] == label and len(parts) == len(fields)+1
    assert [s.split('=')[0] for s in parts[1:]] == fields
    assert all(re.fullmatch(r'[a-z]+=[0-9]+', x) for x in parts[1:])
    return dict(zip(fields, (int(x.split('=')[1]) for x in parts[1:])))


def parse(label, mode, lines, ref, sites):
    if mode != 'native':
        headers = [tag+str(flag) for tag, flag in zip(HEADERS, MODES[mode])]
        assert sorted(lines[:3]) == sorted(headers), (label, lines[:3])
        lines = lines[3:]
    assert len(lines) == len(sites)+2, (label, lines[:4], lines[-1:])
    tc = values(lines[0], 'TC_CHECK', ['retired', 'cond', 'errors', 'done'])
    obs = values(lines[-1], 'OBS', OBS)
    assert tc['done'] == 1 and all(tc[k] == obs[k] for k in ('retired', 'cond', 'errors')), label
    assert obs['count'] == obs['retired'] == int(ref['instructions']), label
    assert 0 < obs['first'] <= obs['cycles'] and obs['cond'] == int(ref['conditional']), label
    assert max(obs[k] for k in ('memory', 'ordering', 'branch')) <= obs['redirects'], label
    totals = {}
    for line in lines[1:-1]:
        m = re.fullmatch(r'SITE (\d+) (\d+) (\d+) (\d+) (\d+)', line)
        assert m, (label, line)
        pc, n, taken, errors, targets = map(int, m.groups())
        assert pc in sites and pc not in totals and (n, taken) == sites[pc], (label, line)
        assert errors + targets <= n and targets <= taken
        totals[pc] = (errors, targets)
    assert totals.keys() == sites.keys() and sum(r[0] for r in sites.values()) == obs['cond']
    assert sum(t[0] for t in totals.values()) == obs['errors']
    assert sum(t[1] for t in totals.values()) == obs['targets']
    return obs, totals


def references(manifest):
    result = {p: {} for p in manifest}
    with (HERE/'sites.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            p, pc = r['program'], int(r['pc'])
            n, taken = int(r['count']), int(r['taken'])
            assert 4096 <= pc < 65536 and not pc%4 and 0 <= taken <= n and n > 0
            assert pc not in result[p] and int(r['word'], 16)&127 == 0x63
            assert int(r['target']) != pc+4
            assert 0 <= int(r['period12_at64']) <= int(r['period12_at32']) <= n
            result[p][pc] = n, taken
    independent = table(HERE/'unicorn.csv')
    for p, rows in result.items():
        assert sum(x[0] for x in rows.values()) == int(manifest[p]['conditional'])
        assert sum(x[1] for x in rows.values()) == int(independent[p]['taken'])
    return result


def outputs(manifest, refs, completed, logs, detail):
    cohorts = {'earlier26': list(manifest)[:26], 'recent11': list(manifest)[26:37],
               'development37': list(manifest)[:37], 'transfer8': list(manifest)[37:],
               'all45': list(manifest)}
    for mode in MODES:
        changes = {}
        for p in sorted(completed):
            for pc, (n, taken) in refs[p].items():
                e0, t0 = logs[p, 'raw'][1][pc]
                e, t = logs[p, mode][1][pc]
                changes[p, pc] = e-e0
                if detail:
                    yield dict(program=p, mode=mode, pc=pc, count=n, taken=taken, raw_errors=e0,
                               errors=e, delta=e-e0, raw_targets=t0, targets=t)
        if detail:
            continue
        for group, names in list(cohorts.items()) + [(p, [p]) for p in sorted(completed)]:
            if not set(names) <= completed:
                continue
            d = {(p, pc): changes[p, pc] for p in names for pc in refs[p]}
            best = min(d, key=lambda k: (-abs(d[k]), k))
            top = d[best]
            delta = sum(d.values())
            raw = sum(logs[p, 'raw'][0]['errors'] for p in names)
            cur = sum(logs[p, mode][0]['errors'] for p in names)
            assert cur-raw == delta
            a = sum(max(-v, 0) for v in d.values())
            b = sum(max(v, 0) for v in d.values())
            assert b-a == delta
            yield dict(group=group, mode=mode, programs=len(names), sites=len(d), raw_errors=raw,
                       errors=cur, delta=delta, lower_sites=sum(v<0 for v in d.values()),
                       higher_sites=sum(v>0 for v in d.values()), gross_lower=a, gross_higher=b,
                       largest_program=best[0] if top else '', largest_pc=best[1] if top else '',
                       largest_delta=top, without_largest=delta-top,
                       gsm8244_errors=logs[GSM[0], mode][1][GSM[1]][0] if GSM in d else '',
                       gsm8244_delta=d.get(GSM, ''), without_gsm8244=delta-d[GSM] if GSM in d else '')


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--scratch', type=Path)
    ap.add_argument('--partial', action='store_true')
    ap.add_argument('--sites', action='store_true', help='show every per-PC comparison instead')
    args = ap.parse_args()
    if args.partial and not args.scratch:
        ap.error('partial mode requires scratch grid and anchors directories')
    manifest = check()
    refs = references(manifest)
    logs = {}
    for anchors in (False, True):
        for p, mode, lines in loadlogs(args.scratch, anchors, args.partial, manifest):
            logs[p, mode] = parse((p, mode), mode, lines, manifest[p], refs[p])
    pairs = {p for p in refs if (p, 'native') in logs and (p, 'raw') in logs}
    for p in pairs:
        assert logs[p, 'native'] == logs[p, 'raw'], ('native disagreement', p)
    completed = {p for p in pairs if all((p, m) in logs for m in MODES)}
    assert args.partial or len(completed) == 45
    print(f'Checked {len(logs)} logs, {len(pairs)} native/raw pairs, {len(completed)} full programs',
          file=sys.stderr)
    writer = None
    for r in outputs(manifest, refs, completed, logs, args.sites):
        if writer is None:
            writer = csv.DictWriter(sys.stdout, list(r), lineterminator='\n')
            writer.writeheader()
        writer.writerow(r)


if __name__ == '__main__':
    main()
