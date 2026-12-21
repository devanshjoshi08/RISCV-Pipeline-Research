"""Exhaustive restricted-family check, independent of the search and of the RTL."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODES = ('identity', 'stride', 'code', 'shuffled')
COL = {'identity': [1 << j if j < 8 else 0 for j in range(40)]}
COL.update(json.loads((HERE.parent/'fold/columns.json').read_text()))
MASK40 = (1 << 40)-1
REPEAT = sum(1 << j for j in range(0, 40, 12))
ERRORS = {0}
for i in range(40):
    ERRORS.update([1 << i, (REPEAT << i) & MASK40])


def linear(mode, d):
    z = 0
    for i, col in enumerate(COL[mode]):
        if d >> i & 1:
            z ^= col
    return z


def proof():
    assert len(ERRORS) == 69 and set(MODES) == set(COL)
    assert COL['stride'] == [1 << (i//5) if i % 5 == 0 else 0 for i in range(40)]
    assert sorted(COL['code']) == sorted(COL['shuffled'])
    lower = sum(sorted(x.bit_count() for x in range(1, 256))[:40])
    assert lower == 76 and (lower+7)//8 == 10
    for mode in MODES:
        cols = COL[mode]
        assert len(cols) == 40 and all(0 <= x < 256 for x in cols)
        sizes = Counter(linear(mode, e) for e in ERRORS)
        widths = [sum(c >> b & 1 for c in cols) for b in range(8)]
        collisions = sum(linear(mode, x ^ y) == 0 for x, y in combinations(ERRORS, 2))
        assert len(sizes) == dict(identity=9, stride=9, code=69, shuffled=59)[mode]
        if mode == 'code':
            assert sum(widths) == lower and max(widths) == 10 and collisions == 0
            assert linear(mode, 1 | 2 | 8) == 0
        yield (mode, len(sizes), collisions, max(sizes.values()), sum(widths), max(widths))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('mode,indices,colliding_pairs,max_class,taps,max_row_weight')
    for result in proof():
        print(*result, sep=',')
