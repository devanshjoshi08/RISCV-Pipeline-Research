"""Compare saved histories of paired retired conditionals at equal PC and ordinal."""
import csv
import re
import sys
import tarfile
from pathlib import Path

run = Path(__file__).resolve().parent.parent / 'run'
if not __debug__:
    raise RuntimeError("checks must be enabled")
pattern = re.compile(rb'^SITE (\d+) (\d+) ([01]) ([01])$', re.M)
low = (1 << 29) - 1
full = (1 << 30) - 1


def decode(h):
    r = h & 4095
    template = r | r << 12 | (r & 63) << 24
    rich = not ((template ^ h) & ((1 << 29) | ((1 << 22)-1)))
    return (template if rich else h) & low


def events(data):
    for m in pattern.finditer(data):
        yield tuple(map(int, m.groups()))


def pairs_new():
    with tarfile.open(run / "rtlnew.tar.xz", "r|xz") as archive:
        waiting = {}
        for entry in archive:
            if not entry.name.endswith("/sim.log"):
                continue
            p, mode = entry.name.split('/')[0].rsplit('_ct', 1)
            waiting[p, mode] = archive.extractfile(entry).read()
            if (p,'30') in waiting and (p,'38') in waiting:
                yield p, events(waiting.pop((p,'30'))), events(waiting.pop((p,'38')))
        assert not waiting


def pairs_dev():
    # Combine the historical guarded RTL raw arm with the new P12 RTL arm.
    waiting = {}
    with tarfile.open(run.parents[1] / 'e29/records.tar.xz', 'r|xz') as t:
        for e in t:
            if e.name.startswith('hard') and e.name.endswith('_ct30/sim.log'):
                p = e.name.split('/')[-2].rsplit('_ct',1)[0]
                assert p not in waiting
                waiting[p] = t.extractfile(e).read()
    assert len(waiting)==26
    for name in ('rtldev.tar.xz','rtleight.tar.xz'):
        with tarfile.open(run / name, 'r|xz') as t:
            for e in t:
                if e.name.endswith('_ct38/sim.log'):
                    p = e.name.split('/')[-2].rsplit('_ct',1)[0]
                    yield p,events(waiting.pop(p)),events(t.extractfile(e).read())
    assert not waiting


def lookup_delta(x):
    # key_for (e24/Table.sv). For a fixed PC, the 14-bit XOR fold is
    # recoverable from index and tag, since index also unmasks the tag.
    return (x ^ (x >> 14) ^ (x >> 28)) & 0x3fff


def collect(raw, p12):
    retired = count = old = new = word = longest = shorter = any_key = 0
    raw_dis = p12_dis = mutual = raw_dis30 = both = 0
    same_key_net = other_key_net = shorter_net = 0
    for (pc, x, a, y), (pc2, h, b, z) in zip(raw, p12, strict=True):
        assert pc == pc2 and y == z and 0 <= x <= full and 0 <= h <= full
        count += 1
        delta = h ^ x
        # Short keys use the most recent 2, 5 and 12 bits which jointly
        # distinguish exactly the 12-bit suffix at a fixed PC.
        long_change = lookup_delta(delta) != 0
        short_change = (delta & 4095) != 0
        word += bool(delta)
        longest += long_change
        shorter += short_change
        any_key += long_change or short_change
        old += a != y
        new += b != y
        diff = (b != y) - (a != y)
        if short_change:
            shorter_net += diff
        elif long_change:
            other_key_net += diff
        else:
            same_key_net += diff
        d = decode(h)
        raw_bad = (x & low) != (retired & low)
        p12_bad = d != (retired & low)
        raw_dis += raw_bad
        raw_dis30 += x != retired
        p12_dis += p12_bad
        mutual += (x & low) != d
        both += raw_bad and p12_bad
        retired = ((retired << 1) | y) & full
    assert same_key_net + shorter_net + other_key_net == new - old
    return (count, old, new, word, longest, shorter, any_key, raw_dis30, raw_dis, p12_dis, both,
            mutual, same_key_net, other_key_net, shorter_net)


def main():
    dev = sys.argv[1:]==['--dev']
    assert dev or len(sys.argv)==1
    names = ['rtldev.csv','rtleight.csv','../../e29/hardDev.csv',
             '../../e29/hardNew.csv'] if dev else ['rtlnew.csv']
    scores, images = {}, {}
    for file in names:
        with (run / file).open() as f:
            for r in csv.DictReader(f):
                if r['mode'] not in ('30','38'):
                    continue
                p = r['program']
                k = (p,r['mode'])
                assert k not in scores and r['model']=='ct' and r['sweep']=='0'
                assert images.setdefault(p,r['sha256'])==r['sha256']
                scores[k] = (int(r['conditional']),int(r['direction_miss']))
    rows = {}
    for p,a,b in (pairs_dev() if dev else pairs_new()):
        data = collect(a,b)
        n, old, new = data[:3]
        assert scores.pop((p,'30')) == (n,old) and scores.pop((p,'38')) == (n,new)
        rows[p] = data
    assert not scores and len(rows) == (26 if dev else 11)
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(('program events raw_misses p12_misses word_changed longest_key_changed '
                  'any_short_key_changed any_key_changed raw30_vs_retired raw29_vs_retired '
                  'p12dec29_vs_retired both29_vs_retired raw29_vs_p12dec29 '
                  'delta_same_keys delta_only_long_key_changed delta_short_key_changed').split())
    for p in sorted(rows):
        out.writerow([p, *rows[p]])
    out.writerow(['all', *map(sum,zip(*rows.values(),strict=True))])


if __name__ == '__main__':
    main()
