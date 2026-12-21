"""Count observed update-context collisions, empirical static ambiguity and packet errors."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
import tarfile
from proof import MODES, HERE, REPEAT, MASK40, ERRORS, linear, proof

if not __debug__:
    raise RuntimeError('Enable assertions')
sys.path.insert(0, str(HERE.parent/'inputs'))
import verify_sim as verify

LOW = (1<<24)-1
LOOKUP = {m: [[linear(m, x << (8*i)) for x in range(256)] for i in range(5)] for m in MODES}


def project(mode, tail):
    a, b, c, d, e = LOOKUP[mode]
    return a[tail & 255] ^ b[tail >> 8 & 255] ^ c[tail >> 16 & 255] ^ d[tail >> 24 & 255] ^ e[tail >> 32]


def native(addr, word):
    # Address is already a halfword address. SoomRV folds three full address bytes.
    x = word ^ (addr & LOW)
    idx = (x ^ x>>8 ^ x>>16 ^ x>>24) & 255
    d = word ^ (word>>1) ^ ((word & 1)<<31)
    tag = (addr ^ d ^ d>>9 ^ d>>18 ^ d>>27) & 511
    return idx | (tag << 8)


def distribution(events):
    # First combine identical (fetch address, complete 64-bit history) records.
    full = {}
    for item in events:
        header, a, h, y, pred = item.split()
        assert header == b'EVENT' and y in (b'0',b'1') and pred in (b'0',b'1')
        addr, history = int(a, 16), int(h, 16)
        assert 0 <= addr < 1<<31 and 0 <= history < 1<<64
        key = addr << 64 | history
        stats = full.setdefault(key, [0, 0, 0])
        stats[0] += 1
        stats[1] += y == b'1'
        stats[2] += y != pred
    groups = defaultdict(list)
    for key, (n, y, bad) in full.items():
        addr, tail, recent = key >> 64, key >> 24 & MASK40, key & LOW
        nom = ((recent >> 12) * REPEAT) & MASK40
        d = tail ^ nom
        chain = d ^ ((d << 12) & MASK40)
        kind = 'outside'
        if not d:
            kind = 'nominal'
        elif d.bit_count() == 1:
            kind = 'overlap' if chain.bit_count() == 1 else 'isolated'
        elif chain.bit_count() == 1:
            kind = 'chain'
        assert (d in ERRORS) == (kind != 'outside')
        groups[addr << 24 | recent].append((tail, kind, n, y, bad))
    return groups


def measure(groups, mode, restricted):
    counts = Counter()
    physical = {}
    for key, tails in groups.items():
        bins = {}
        total = positive = 0
        for tail, kind, n, y, bad in tails:
            if restricted and kind == 'outside':
                continue
            counts[kind] += n
            counts[kind+'_wrong'] += bad
            total += n
            positive += y
            z = project(mode, tail)
            cell = bins.setdefault(z, [0, 0, 0, 0, 0])
            cell[0] += 1
            cell[1] += n
            cell[2] += y
            cell[3] += bad
            cell[4] += min(y, n-y)
        if not bins:
            continue
        counts['contexts'] += 1
        counts['events'] += total
        counts['taken'] += positive
        counts['recent_floor'] += min(positive, total-positive)
        distinct = sum(b[0] for b in bins.values())
        counts['full_keys'] += distinct
        counts['projected_keys'] += len(bins)
        if distinct > 1:
            counts['multiple_contexts'] += 1
            counts['multiple_events'] += total
        if distinct > len(bins):
            counts['alias_contexts'] += 1
        harmful = False
        for z, (k, n, y, err, best) in bins.items():
            counts['packet_wrong'] += err
            counts['full_floor'] += best
            local = min(y, n-y)
            counts['projected_floor'] += local
            counts['excess'] += local-best
            if k > 1:
                counts['alias_pairs'] += k*(k-1)//2
                counts['alias_events'] += n
                counts['alias_wrong'] += err
            if local > best:
                assert k > 1
                harmful = True
                counts['split_events'] += n
                counts['split_wrong'] += err
            index_tag = native(key >> 24, (key & LOW) | z << 24)
            bucket = physical.setdefault(index_tag, [0, 0])
            bucket[0] += n
            bucket[1] += y
        counts['split_contexts'] += harmful
    counts['native_keys'] = len(physical)
    counts['native_floor'] = sum(min(yes,n-yes) for n, yes in physical.values())
    counts['extra_fold'] = counts['native_floor'] - counts['projected_floor']
    assert counts['full_floor'] <= counts['projected_floor'] <= counts['recent_floor']
    assert counts['extra_fold'] >= 0
    if mode == 'code' and restricted:
        assert counts['alias_pairs'] == counts['excess'] == 0
    return counts


def records(root, partial, expected):
    if root:
        paths = list((root/'fold').glob('*.log'))
        assert set(p.name for p in paths) <= expected
        for path in sorted(paths):
            raw = path.read_bytes()
            if raw or not partial:
                yield path.name, raw
    else:
        with tarfile.open(HERE.parent/'fold/fold.tar.xz','r|xz') as src:
            for item in src:
                assert item.isfile() and item.name in expected and 0 < item.size < 32<<20
                yield item.name, src.extractfile(item).read()


FIELDS = ('events taken packet_wrong nominal isolated chain overlap outside nominal_wrong isolated_wrong '
          'chain_wrong overlap_wrong outside_wrong contexts full_keys projected_keys native_keys '
          'multiple_contexts multiple_events alias_contexts alias_pairs alias_events alias_wrong '
          'split_contexts split_events split_wrong recent_floor full_floor projected_floor excess '
          'native_floor extra_fold').split()


def run(root, partial, sites=False):
    assert len(list(proof())) == 4
    manifest = verify.check()
    refs = verify.references(manifest)
    names = list(manifest)
    base = {p: verify.parse((p,m),m,lines,manifest[p],refs[p]) for p,m,lines in
            verify.loadlogs(None,True,False,names)}
    expected = {f'{p}_{m}.log' for p in names for m in MODES}
    seen, obs, result, actual = set(), {}, {}, {}
    for name, raw in records(root, partial, expected):
        assert name not in seen
        seen.add(name)
        p, m = name[:-4].rsplit('_', 1)
        if partial and b'OBS cycles=' not in raw:
            continue
        header, body = raw.split(b'\n', 1)
        assert header == f'FOLD {MODES.index(m)}'.encode()
        i = body.index(b'TC_CHECK ')
        summary = verify.parse(name, 'native', body[i:].decode('ascii').splitlines(), manifest[p], refs[p])
        obs[p,m], actual[p,m] = summary
        if m != 'identity':
            assert i == 0
            continue
        assert summary == base[p]
        if sites:
            continue
        groups = distribution(body[:i].splitlines())
        for model in MODES:
            for scope in ('family', 'all'):
                result[p,model,scope] = measure(groups,model,scope == 'family')
        for scope in ('family', 'all'):
            for stat in ('events', 'taken', 'packet_wrong', 'full_floor', 'multiple_events'):
                assert len({result[p,model,scope][stat] for model in MODES}) == 1
    assert partial or expected == seen
    complete = {p for p in names if all((p,m) in obs for m in MODES)}
    print('Complete programs', len(complete), 'verified jobs', len(obs), file=sys.stderr)
    if sites:
        rows = []
        for p in sorted(complete):
            for pc, (count,taken) in refs[p].items():
                values = {m: actual[p,m][pc][0] for m in MODES}
                row = dict(program=p,pc=pc,count=count,taken=taken,**values)
                row.update({m+'_delta': values[m]-values['identity'] for m in MODES[1:]})
                rows.append(row)
        for m in MODES[1:]:
            assert sum(r[m+'_delta'] for r in rows) == sum(obs[p,m]['errors'] - obs[p,'identity']['errors'] for p in complete)
        yield from sorted(rows,key=lambda r:(-abs(r['code_delta']),r['program'],r['pc']))
        return
    cohort = {'earlier26': names[:26], 'recent11': names[26:37], 'transfer8': names[37:], 'all45': names}
    for group, members in list(cohort.items()) + [(p,[p]) for p in names]:
        if not set(members) <= complete:
            continue
        for m in MODES:
            for scope in ('family', 'all'):
                summed = Counter()
                for p in members:
                    summed.update(result[p,m,scope])
                row = dict(group=group, scope=scope, mode=m, programs=len(members))
                row.update({k: summed[k] for k in FIELDS})
                for label in ('cycles','errors','cond'):
                    row['whole_'+label] = sum(obs[p,m][label] for p in members)
                yield row


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--scratch', type=Path)
    cli.add_argument('--partial', action='store_true')
    cli.add_argument('--sites', action='store_true', help='emit paired direction errors for every retired conditional PC')
    args = cli.parse_args()
    if args.partial and not args.scratch:
        cli.error('partial requires scratch')
    data = list(run(args.scratch,args.partial,args.sites))
    writer = csv.DictWriter(sys.stdout,list(data[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
