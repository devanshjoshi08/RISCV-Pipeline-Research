"""Synthetic fixed-address audit of the SoomRV 32-history bank. No trace inputs."""
from collections import Counter
from csv import writer
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')

NAMES = ('literal', 'spread', 'complete', 'two_tag_bits')
LOW = (1 << 32) - 1


def key(w):
    """Pack row in bits 0..7 and tag in 8..16. Common address terms omitted."""
    assert 0 <= w <= LOW
    row = (w ^ (w >> 8) ^ (w >> 16) ^ (w >> 24)) & 255
    diff = w ^ ((w >> 1) | (w & 1) << 31)
    tag = (diff ^ (diff >> 9) ^ (diff >> 18) ^ (diff >> 27)) & 511
    return row | tag << 8


def span(columns):
    image = {0}
    for c in columns:
        image |= {v ^ c for v in image}
    return image


def rank(columns):
    return len(span(columns)).bit_length() - 1


def template(p):
    return (p | p << 12 | p << 24) & LOW


def keys(p, d):
    """Fixed-address affine formulas on 12 template bits and 5 distance bits."""
    a = key(template(p) ^ ((96 + d) << 24))
    b = a ^ (0x19884 if d & 4 else 0)
    return a, b, b ^ ((p & 1) << 8), a ^ ((p & 1) << 8) ^ ((d & 4) << 7)


def from_word(x):
    """Direct view before fold, including the literal cap and partial bypass."""
    mismatch = (x ^ (x << 12)) & ((1 << 64) - 4096)
    n = (mismatch & -mismatch).bit_length() - 1 if mismatch else 64
    w = x & LOW
    if n < 32:
        return (key(w),) * 4
    m = 159 - min(63, n)
    literal = w ^ (m << 24)
    spread = (literal & ~(1 << 26)) | (w & (1 << 26))
    spread ^= ((literal ^ w) & (1 << 26)) << 5
    a, b = key(literal), key(spread)
    return a, b, b ^ ((x & 1) << 8), a ^ ((x & 1) << 8) ^ (((literal ^ w) >> 17) & 512)


def check():
    raw = span(key(1 << i) for i in range(32))
    periodic = Counter(key(template(p)) for p in range(4096))
    assert len(raw) == 65536 and all((v >> 8).bit_count() % 2 == 0 for v in raw)
    assert len(periodic) == 2048 and set(periodic.values()) == {2}
    assert set(periodic) <= raw
    # The native linear map is balanced over its image. Remove all eligible low words.
    nonperiodic = {v: (1 << 32) // len(raw) - periodic[v] for v in raw}
    assert min(nonperiodic.values()) == 65534
    assert sum(nonperiodic.values()) == (1 << 32) - 4096
    assert key((1 << 26) ^ (1 << 31)) == 0x19884
    assert key(template(0x161)) == key(7 << 24)
    # Test coordinates individually and exhaust the whole feature domain.
    zero = keys(0, 0)
    cols = [keys(1 << i, 0) for i in range(12)] + [keys(0, 1 << i) for i in range(5)]
    columns = [[v[j] ^ zero[j] for v in cols] for j in range(4)]
    counts = [Counter() for _ in NAMES]
    changes = [0] * 4
    flipped = [0] * 4
    for p in range(4096):
        x = p * ((1 << 72) - 1) // 4095 & ((1 << 64) - 1)
        assert template(p) == x & LOW
        assert from_word(x) == keys(p, 0)
        for i in range(12, 32):
            assert from_word(x ^ (1 << i)) == (key(template(p) ^ (1 << i)),) * 4
        for d in range(32):
            vals = keys(p, d)
            assert from_word(x ^ (1 << (63 - d))) == vals
            for j, v in enumerate(vals):
                counts[j][v] += 1
                changes[j] += v != vals[0]
                flipped[j] |= v ^ vals[0]
                row, tag = v & 255, v >> 8
                q = ((row >> 4) ^ (tag >> 1) ^ (tag >> 4)) & 1
                assert q == 1 ^ (int(j != 0) & (d >> 2))
                parity = tag.bit_count() % 2
                assert parity == (0, 0, p & 1, (p ^ (d >> 2)) & 1)[j]
    for j, name in enumerate(NAMES):
        r = rank(columns[j])
        dr = rank(v ^ w for v, w in zip(columns[j], columns[0]))
        support = counts[j]
        aliases = sum(n for v, n in support.items() if v in nonperiodic)
        conflicts = sum(n * nonperiodic.get(v, 0) for v, n in support.items())
        assert r == (15, 16, 17, 17)[j] and dr == (0, 1, 2, 2)[j]
        assert len(support) == 1 << r and set(support.values()) == {1 << (17 - r)}
        assert changes[j] == (0, 65536, 98304, 98304)[j]
        assert aliases == (131072, 131072, 65536, 65536)[j]
        if j >= 2:
            assert conflicts == (1 << 32) - 4096
        yield (name, r, dr, len(support), 1 << (17 - r), changes[j], flipped[j].bit_count(), aliases, conflicts)


if __name__ == '__main__':
    rows = list(check())
    w = writer(sys.stdout, lineterminator='\n')
    w.writerow(('mode', 'rank', 'rank_vs_literal', 'keys', 'pairs_per_key', 'pairs_changed_vs_literal',
                'output_bits_ever_changed', 'pairs_sharing_nonperiodic_key', 'cross_pairs'))
    w.writerows(rows)
