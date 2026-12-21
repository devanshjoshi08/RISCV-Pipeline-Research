"""Rebuild the fixed selection, all RSD outcomes and the paired contrasts."""
import argparse
import csv
import io
from pathlib import Path
import sys
import tarfile
from freeze import select

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
TC = HERE.parents[2]
sys.path.insert(0, str(TC/'admission'))
import audit
from audit import records, verify
audit.extend()


def csv_bytes(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def grid(cases):
    for r in cases:
        for kind in ('suppress', 'inject'):
            label = f"{r['program']}_{r['model']}_{kind}"
            jobs = [f"{r['program']}_{r['model']}{mode}" for mode in ('30', '38')]
            yield r, kind, label, jobs


def sources(cases, scratch):
    tasks = {}
    for _, _, label, jobs in grid(cases):
        folder = scratch/label
        rows = verify.read_csv(folder/'summary.csv')
        assert list(map(verify.key, rows)) == jobs and len(list(folder.glob('*/sim.log'))) == 2
        for job, r in zip(jobs, rows, strict=True):
            assert records.digest(folder/job/'code.hex') == r['sha256']
            tasks[label+'/'+job] = r
    assert len(tasks) == 4*len(cases)
    return tasks


def controls(cases):
    """Re-read selected native arms, including the untouched side of suppression."""
    groups = {}
    for r, kind, _, jobs in grid(cases):
        if kind != 'suppress':
            continue
        for job in jobs:
            label = ('extra_' if job.endswith('cl38') else '') + r['cohort']
            path = (TC/'admission/train_0_transfer.tar.xz' if r['cohort'] == 'transfer'
                    else TC/'run'/(label+'.tar.xz'))
            groups.setdefault(path, set()).add(job)
    controls = {}
    for path, wanted in groups.items():
        with tarfile.open(path, 'r|xz') as t:
            parts = {}
            for item in t:
                job, name = item.name.split('/')
                if job in wanted:
                    assert item.isfile() and name not in parts.setdefault(job, {})
                    parts[job][name] = t.extractfile(item).read()
        assert parts.keys() == wanted
        for job in wanted:
            files = [parts[job][n] for n in verify.FILES]
            native = verify.parse(job, files, audit.refs, False)[0]
            if path.name == 'train_0_transfer.tar.xz':
                assert numeric(files[-1], b'EXIT_TRAIN', 5) == [(0, int(native['writes']), 0, 0, 0)]
            controls[job] = native, files[-1]
    assert len(controls) == 2*len(cases)
    for case, kind, _, jobs in grid(cases):
        if kind == 'suppress':
            a, b = [{w[2] for w in numeric(controls[j][1], b'APPLIED', 4)} for j in jobs]
            assert a ^ b == {case['focus']}
    return controls


def numeric(log, name, size):
    rows = [tuple(map(int, s.split()[1:])) for s in log.splitlines() if s.startswith(name+b' ')]
    assert all(len(r) == size for r in rows)
    return rows


def inspect(case, kind, job, files, control):
    focus = case['focus']
    at = case['force_at'] if kind == 'inject' else 0
    log = files[-1]
    setup = f'SETTING {at} {focus} 0'.encode()
    assert numeric(log, b'SETTING', 3) == [(at, focus, 0)]
    assert numeric(log, b'ERASED', 1) == [(0,)]
    assert b'EXIT_TRAIN ' not in log and b'EXIT_FALLBACK ' not in log
    # Validate intervention-specific header before normalizing it for the common verifier.
    canonical = log.replace(setup, b'SETTING -1 455 0')
    row = verify.parse(job, files[:-1]+[canonical], audit.refs, False)[0]
    cmax, nmax = int(row['cycles']), int(row['instructions'])
    req = numeric(log, b'REQUEST', 3)
    writes = numeric(log, b'APPLIED', 4)
    assert len(req) <= 40 and len(writes) <= 41
    assert all(w[3] in (0, 1) for w in writes)
    for series in (req, writes):
        prev_c = prev_n = 0
        for c, n, i, *_ in series:
            assert prev_c < c <= cmax and prev_n <= n <= nmax and 0 <= i < 1024
            prev_c, prev_n = c, n
    assert [s for s in log.splitlines() if s.startswith(b'MD_EVENT ')] == [
        f'MD_EVENT {c-1} index {i}'.encode() for c, _, i in req[:20]]
    assert [w[:3] for w in writes if w[-1] == 0] == [r for r in req if r[2] != focus]
    forced = [w for w in writes if w[-1] != 0]
    assert len(forced) == int(kind == 'inject')
    cycle = count = lag = ''
    if forced:
        (cycle, count, index, flag), = forced
        assert index == focus and flag == 1 and count >= at
        lag = count - at
    side = 'raw' if row['mode'] == '30' else 'p12'
    native, oldlog = control
    assert int(native['cycles']) == int(case[side+'_cycles'])
    previous = numeric(oldlog, b'APPLIED', 4)
    assert len(previous) < 40 and all(w[3] == 0 for w in previous)
    assert [w[:3] for w in previous] == numeric(oldlog, b'REQUEST', 3)
    native_events = [w for w in previous if w[2] == focus]
    assert bool(native_events) == (case['source'] == side)
    if native_events:
        assert native_events[0] == (case['first_cycle'], case['force_at'], focus, 0)
    elif kind == 'suppress':
        verify.same(row, native, job)
        assert writes == numeric(oldlog, b'APPLIED', 4)
        assert req == numeric(oldlog, b'REQUEST', 3)
    return dict(**row, treatment=kind, focus=focus, force_at=at, injected_cycle=cycle,
                injected_committed=count, threshold_overshoot=lag, requests_logged=len(req),
                focus_requests_logged=sum(q[2] == focus for q in req), capped=int(len(req) == 40),
                observed_indices=' '.join(map(str, sorted({w[2] for w in writes}))))


def contrasts(cases, data, native):
    result = []
    for case, kind, _, jobs in grid(cases):
        a, b = [data[job, kind] for job in jobs]
        assert a['mode'] == '30' and b['mode'] == '38'
        assert all(a[k] == b[k] for k in ('instructions', 'conditional', 'sha256', 'model'))
        if kind == 'suppress':
            x, y = [native[job][0] for job in jobs]
            gap = int(y['cycles']) - int(x['cycles'])
            assert int(y['direction_miss']) - int(x['direction_miss']) == int(case['delta_direction_misses'])
            r = dict(program=case['program'], model=case['model'], focus=case['focus'],
                     native_gap=gap, native_miss_gap=case['delta_direction_misses'])
            result.append(r)
        diff = int(b['cycles']) - int(a['cycles'])
        miss = int(b['direction_miss']) - int(a['direction_miss'])
        r.update({kind+'_gap': diff, kind+'_gap_change': diff-gap, kind+'_miss_gap': miss,
                  kind+'_sign_flip': int(diff*gap < 0),
                  kind+'_equal_final_sets': 'unknown' if a['capped'] or b['capped'] else
                  int(a['observed_indices'] == b['observed_indices'])})
        if kind == 'inject':
            r.update(raw_applied=a['injected_committed'], p12_applied=b['injected_committed'],
                     requested=case['force_at'])
    return result


def deterministic(log):
    # Verilator includes wall times and path-dependent report lines.
    return [s for s in log.splitlines() if not s.startswith(b'- ')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--pack', type=Path, help='archive a fresh job directory')
    action.add_argument('--replay', type=Path, help='compare a fresh replay to the archive')
    args = parser.parse_args()
    cases = list(select(HERE.parent/'divergence.csv'))
    assert len(cases) == 9 and csv_bytes(cases) == (HERE/'selection.csv').read_bytes()
    archive = HERE/'runs.tar.xz'
    root = args.pack or args.replay
    if root:
        tasks = sources(cases, root)
        if args.pack:
            records.make(archive, tasks, root)
    native = controls(cases)
    data = {}
    with verify.archive(archive) as load:
        for case, kind, label, jobs in grid(cases):
            for job in jobs:
                name = label+'/'+job
                files = load(name)
                row = inspect(case, kind, job, files, native[job])
                if root:
                    common = {k: row[k] for k in tasks[name]}
                    verify.same(common, tasks[name], name)
                    for i, filename in enumerate(verify.FILES[1:], start=1):
                        fresh = (root/name/filename).read_bytes()
                        if filename == 'sim.log':
                            assert deterministic(fresh) == deterministic(files[i]), name
                        else:
                            assert fresh == files[i], name
                assert (job, kind) not in data
                data[job, kind] = row
    pairs = contrasts(cases, data, native)
    for name, rows in [('runs.csv', list(data.values())), ('effects.csv', pairs)]:
        path = HERE/name
        if args.pack and not path.exists():
            path.write_bytes(csv_bytes(rows))
        assert path.read_bytes() == csv_bytes(rows), name
    print(len(cases), 'single-index pairs,', len(data), 'jobs,',
          sum(r['threshold_overshoot'] not in ('', 0) for r in data.values()), 'late injections,',
          sum(r['capped'] for r in data.values()), 'capped logs verified')


if __name__ == '__main__':
    main()
