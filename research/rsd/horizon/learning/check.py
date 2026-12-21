"""Rebuild and compare the archived bimodal training screen with one worker."""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import os
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit("Enable assertions")
HOME = Path(__file__).resolve().parent
SURVIVAL = HOME.parents[1]/"tc"/"survival"
sys.path.insert(0, str(SURVIVAL))
import readlogs
import selection

PLAN = '7fdcc2789cfc4f7adc9dae2973df23ec5d599407417168b47762641234978554'
MODES = ['exit', 'repeat', 'older', 'tag', 'row']
RULES = ['All', 'Provider', 'Hysteresis', 'Errors']
COUNTS = 'updates regular loop base eligible full_updates low_updates base_errors errors fixes harms'.split()


def table(records):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue().encode()


def replay(tmp, audit):
    with (SURVIVAL/'requests.csv').open() as f:
        expected = {(r['program'], r['mode']): r for r in csv.DictReader(f)}
    assert len(expected) == 30
    exe = tmp/'learn'
    subprocess.run([os.getenv('CXX', 'c++'), '-std=c++17', '-O3', '-Werror', '-Wall', '-Wextra',
                    HOME/'replay.cc', '-o', exe], check=True)
    subprocess.run([exe, '--test'], check=True)
    runs, packets, bounds = [], [], []
    for name, raw in readlogs.logs():
        program, mode = name[:-4].rsplit('_', 1)
        original = expected.pop((program, mode))
        assert mode in MODES
        second = selection.decode(raw, (SURVIVAL/'select'/(name+'.xz')).read_bytes())
        assert second.count(b'\nY ') == int(original['loop'])
        audit.append(f"{name} {hashlib.sha256(second).hexdigest()}")
        # Keep archive decoding, staging and simulation sequential.
        with tempfile.TemporaryFile(dir=tmp) as fd:
            fd.write(second)
            fd.seek(0)
            outcome = subprocess.check_output([exe], stdin=fd, text=True)
        seen = []
        for line in outcome.splitlines():
            kind, idx, *values = line.split()
            rule = RULES[int(idx)]
            row = dict(program=program, mode=mode, rule=rule)
            nums = list(map(int, values))
            if kind == 'bound':
                base, best, wrong, saving = nums
                assert saving == base-best and wrong == int(original['wrong'])
                bounds.append(dict(program=program, mode=mode, base_errors=base, oracle_errors=best,
                                   regular_errors=wrong, max_saving=saving))
                continue
            if kind == 'pc':
                pc, fixes, harms = nums
                packets.append(dict(**row, halfword_pc=pc, fixes=fixes, harms=harms, delta=harms-fixes))
                continue
            assert kind == 'run' and len(nums) == len(COUNTS)
            seen.append(rule)
            row.update(zip(COUNTS, nums))
            for field in ['updates', 'regular', 'loop']:
                assert row[field] == int(original[field])
            assert row['errors'] == int(original['wrong']) + row['harms'] - row['fixes']
            assert row['eligible'] <= row['base'] <= row['regular']
            assert row['full_updates'] + row['low_updates'] <= row['updates']
            if rule == 'All':
                assert row['harms'] == row['fixes'] == 0
            if rule == 'Hysteresis':
                assert row['full_updates'] + row['low_updates'] == row['updates']
                assert row['full_updates'] == runs[-1]['full_updates']
            runs.append(row)
        assert seen == RULES
    assert not expected and len(runs) == 120
    for row in runs:
        rows = [q for q in packets if all(q[field] == row[field] for field in ['program','mode','rule'])]
        for field in ['fixes','harms']:
            assert row[field] == sum(q[field] for q in rows)
    assert len(bounds) == 30
    return runs, packets, bounds


def evaluate(runs):
    totals = []
    screen = []
    candidate = 'Hysteresis'
    for mode in MODES:
        costs = {}
        for rule in RULES:
            cases = [r for r in runs if r['mode'] == mode and r['rule'] == rule]
            costs[rule] = {r['program']:r['errors'] for r in cases}
            assert len(costs[rule]) == 6
            totals.append(dict(mode=mode, rule=rule, **{f:sum(r[f] for r in cases) for f in COUNTS}))
        for control in ['All','Provider','Errors']:
            changes = [n-costs[control][p] for p,n in costs[candidate].items()]
            delta = sum(changes)
            wins = sum(n<0 for n in changes)
            ties = changes.count(0)
            remaining = [delta-n for n in changes]
            screen.append(dict(mode=mode, against=control, delta=delta, wins=wins, ties=ties,
                               losses=6-wins-ties, omit_min=min(remaining), omit_max=max(remaining)))
    primary = [s for s in screen if s['mode']=='exit']
    sensitivity = sum(s['delta']<0 for s in screen if s['mode']!='exit' and s['against']=='All')
    gate = dict(relative=(-100*primary[0]['delta'] >= totals[0]['errors']),
                broad=all(s['wins']>=4 for s in primary),
                leave_one=all(s['omit_max']<0 for s in primary),
                sensitivity=sensitivity>=3)
    decision = 'KEEP' if all(gate.values()) else 'KILL'
    return totals, screen, f"{decision} {gate} sensitivity wins={sensitivity}/4"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate evidence')
    args = parser.parse_args()
    assert hashlib.sha256((HOME/'PLAN.md').read_bytes()).hexdigest() == PLAN
    audit = [f'plan sha256 {PLAN}', 'Reconstructed captures including Y records, SHA-256']
    with tempfile.TemporaryDirectory() as tmp:
        runs, packets, bounds = replay(Path(tmp), audit)
    totals, screen, decision = evaluate(runs)
    audit.append(decision)
    files = {'bound.csv':table(bounds), 'images.csv':table(runs), 'packets.csv':table(packets), 'totals.csv':table(totals),
             'screen.csv':table(screen), 'audit.txt':('\n'.join(audit)+'\n').encode()}
    for name, data in files.items():
        if args.write:
            (HOME/name).write_bytes(data)
        assert (HOME/name).read_bytes() == data, name
    print('Verified 30 captures, four rules, 120 cases')
    print(decision)


if __name__ == '__main__':
    main()
