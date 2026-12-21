"""Read all 62 matched comparisons from logs. Use no scores to construct the estimates."""
import csv
from pathlib import Path
import re
import sys
import tarfile
from statistics import mean
from blind import FIELDS, comparison, parse, read

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / 'threshold'
GROUPS = [('old45', 45, 'inputs', 'core', 'loop'), ('new9', 9, 'newapps', 'validation', 'validation'),
          ('confirmation', 8, 'finalapps', 'blind', 'blind')]
RULES = [('', 'raw'), ('L', 'both'), ('E', 'exit')]


def key(w):
    # SoomRV 32-history bank. Common packet address cancels in key differences.
    row = tag = 0
    for j in range(32):
        bit = (w >> j) & 1
        row ^= bit << (j % 8)
        tag ^= (bit ^ ((w >> ((j+1) % 32)) & 1)) << (j % 9)
    return row, tag


def logic():
    def remap(x):
        w = x & 0xffffffff
        return w ^ (0x60000000 if w >> 12 == w & 0xfffff else 0)

    words = [(p | (p << 12) | (p << 24)) & 0xffffffff for p in range(4096)]
    raw = set()
    fixed = set()
    for w in words:
        v = remap(w)
        assert v != w and remap(v) == v
        a, b = key(w)
        c, d = key(v)
        assert (a ^ c, b ^ d) == (0x60, 0x00a)
        assert (b & 1) == (b >> 3 & 1) and (d & 1) != (d >> 3 & 1)
        raw.add((a, b))
        fixed.add((c, d))
    for keys in (raw, fixed):
        assert len(keys) == 2048
        assert len({i for i, t in keys}) == 256 and len({t for i, t in keys}) == 64
    assert raw.isdisjoint(fixed)
    # These are complete sets for arbitrary synthetic histories at a fixed address.
    # The full-image check builds the linear span one input bit at a time.
    all_keys = {(0, 0)}
    for j in range(32):
        r, t = key(1 << j)
        all_keys |= {(x ^ r, y ^ t) for x, y in all_keys}
    assert len(all_keys) == 65536 and raw | fixed <= all_keys
    stabilizers = {b for b in range(256) if key(b << 24) in raw}
    assert stabilizers == {0, 7, 0x48, 0x4f, 0xb2, 0xb5, 0xfa, 0xfd}
    assert key(0x61161161) == key(7 << 24)
    for masks, multiplicity in [(range(96, 128), 16), ([(1 << k) - 1 for k in range(9)], 8)]:
        union = set()
        for b in masks:
            r, t = key(b << 24)
            union |= {(x ^ r, y ^ t) for x, y in raw}
        assert len(union) == multiplicity * len(raw)
        assert {a ^ b for a in masks for b in masks} & stabilizers == {0, 7}
    for n in range(12, 65):
        literal = 0 if n < 32 else 159 - min(n, 63)
        common = 0 if n < 32 else 96
        assert (literal ^ common) == (0 if n < 32 else max(0, 63 - n))
        assert (literal == common) == (n < 32 or n >= 63)
    assert remap(0) == remap(0x60000000)
    # The same low 32, different n. Literal separates these two by row.
    assert remap(0) == remap(1 << 32)
    assert key(96 << 24)[0] != key(127 << 24)[0]


def jobs(group, core, loop, programs):
    quant = 'blind/q' if core == 'blind' else 'quant/' + group + '_grid'
    qloop = 'blind/qloop' if core == 'blind' else 'quant/' + group + '_guard'
    packs = [(core + '/native', 'native'), (core + '/sim', 'raw long joint projection'),
             (loop + '/guard', 'base baseJ both bothJ exit exitJ'), (quant, 'literal quantized'),
             (qloop, 'literalL quantizedL'), ('exits/' + group, 'literalE quantizedE'),
             ('threshold/' + group + '_grid', 'fixed'), ('threshold/' + group + '_guard', 'fixedL fixedE')]
    for name, labels in packs:
        want = {f'{p}_{m}.log': (p, m) for p in programs for m in labels.split()}
        with tarfile.open(ROOT / (name + '.tar.xz'), mode='r|xz') as src:
            for item in src:
                assert item.isfile() and 0 < item.size < 1 << 26
                p, m = want.pop(item.name)
                if m in ('long', 'joint', 'projection', 'base', 'baseJ', 'exitJ', 'bothJ'):
                    continue
                yield p, m, src.extractfile(item).read()
        assert not want


def checked(p, m, buf, info, refs):
    rule = 2 if m == 'both' or m.endswith('L') else 1 if m == 'exit' or m.endswith('E') else 0
    changed = m.startswith(('fixed', 'literal', 'quantized'))
    lines = [f'TRIP {rule}'] if rule else []
    if m != 'native':
        lines += ['TC_HISTORY W=64 K=56 P=12 enabled=0', f'TC_LOCAL cap=63 enabled={int(changed)}',
                  f'TC_SHORT W=32 K=24 P=12 enabled={int(changed)}']
    if changed:
        lines += ['REMAP32 constant=60000000' if m.startswith('fixed') else
                  f'QUANT {int(m.startswith("quantized"))}']
    before, body = buf.split(b'TC_CHECK ')
    prefix = ''.join(line + '\n' for line in lines).encode('ascii')
    assert before.startswith(prefix), (p, m, before[:180])
    votes = before[len(prefix):]
    changes = []
    for line in votes.splitlines():
        event = re.fullmatch(rb'OVERRIDE ([a-f0-9]{8}) ([01]) ([01]) ([01])', line)
        assert rule and event, (p, m, line)  # Reject any FIFO drop as well.
        pc, old, new, actual = event.groups()
        assert 0 < int(pc, 16) < 32768 and old != new
        changes.append(new == actual)
    # Reuse only the independent reader's headerless retirement and SITE checks.
    stats, sites, _, _ = parse(p, 'native', b'TC_CHECK ' + body, info, refs)
    stats.update(corrected=sum(changes), introduced=changes.count(False), overrides=len(changes))
    return stats, sites, votes, body


def audit(group, count, folder, core, loop):
    meta = {r['program']: r for r in read(ROOT / folder / 'manifest.csv')}
    assert len(meta) == count
    refs = {p: {} for p in meta}
    for r in read(ROOT / folder / 'sites.csv'):
        p, pc = r['program'], int(r['pc'])
        assert pc not in refs[p] and 0 <= int(r['taken']) <= int(r['count'])
        refs[p][pc] = (int(r['count']), int(r['taken']))
    data = {}
    for p, m, buf in jobs(group, core, loop, meta):
        assert (p, m) not in data
        data[p, m] = checked(p, m, buf, meta[p], refs[p])
    assert len(data) == 13 * count
    for p in meta:
        assert sum(n for n, _ in refs[p].values()) == int(meta[p]['conditional'])
        assert data[p, 'raw'] == data[p, 'native']
    results = read(FIX / (group + '_results.csv'))
    assert len(results) == 3*count
    assert {(r['program'], r['mode']) for r in results} == {(p, 'fixed'+s) for p in meta for s, _ in RULES}
    for r in results:
        assert r['group'] == group
        obs = data[r['program'], r['mode']][0]
        assert all(int(r[k]) == obs[k] for k in FIELDS)
    published = read(FIX / (group + '_summary.csv'))
    expected = {(r['mode'], r['base']): r for r in published}
    assert len(expected) == len(published) == 9
    for s, raw in RULES:
        f, lit, q = [label + s for label in ('fixed', 'literal', 'quantized')]
        for i, (a, b) in enumerate([(f, raw), (lit, f), (q, f), (lit, raw), (q, raw), (f, lit)]):
            summary, per = comparison(data, list(meta), a, b)
            if i < 3:
                r = expected.pop((a, b))
                assert r['group'] == group
                mpki = mean(x['delta_errors'] * 1000 / int(meta[x['program']]['instructions']) for x in per)
                cols = dict(cycles='change_pct', wins='lower', ties='equal', losses='higher', median='median_pct',
                            loo_min='min1', loo_max='max1', exclude_startup='no_startup_pct', sites_better='lower_sites',
                            sites_worse='higher_sites', gross_saved='gross_saved', gross_added='gross_added')
                test = {k: summary[v] for k, v in cols.items()}
                test['delta_mpki'] = mpki
                for k in FIELDS[5:]:
                    test[k] = sum(data[p, a][0][k] - data[p, b][0][k] for p in meta)
                for name, fn in [('best', min), ('worst', max)]:
                    test[name+'_delta'] = fn(x['change_pct'] for x in per)
                    assert any(x['program'] == r[name] and x['change_pct'] == test[name+'_delta'] for x in per)
                for k, v in test.items():
                    assert abs(float(r[k]) - v) < 5.01e-8, (group, a, b, k, r[k], v)
            # These PCs were selected in previous diagnostics and are descriptive only.
            sites = {}
            for p, pc in [('fastlz', 6492), ('cobs', 6284), ('cobs', 6364)]:
                sites[f'{p}_{pc}_delta'] = data[p,a][1][pc][0] - data[p,b][1][pc][0] if p in meta else ''
            yield dict(group=group, **summary, **sites)
    assert not expected
    print(f'{group} passed {len(data)} logs, {len(results)} fixed jobs, {len(published)} contrasts', file=sys.stderr)


if __name__ == '__main__':
    logic()
    rows = [r for group in GROUPS for r in audit(*group)]
    out = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator='\n')
    out.writeheader()
    for r in rows:
        out.writerow({k: f'{v:.7f}' if isinstance(v, float) else v for k, v in r.items()})
