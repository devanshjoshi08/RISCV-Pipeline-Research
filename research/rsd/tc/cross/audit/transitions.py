"""Enumerate the two-write model for a row in the SoomRV counter array."""
from itertools import product
import csv
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')


def commit(resident, latched, vote, init):
    if init:
        return 2 if vote else 1
    if vote and latched != 3:
        return latched + 1
    if not vote and latched != 0:
        return latched - 1
    return resident  # No NB assignment on a saturated request.


def test():
    for state, a, b in product(range(4), range(2), range(2)):
        first = commit(state, state, a, False)
        adjacent = commit(first, state, b, False)
        serial = max(0, min(3, max(0, min(3, state + 2*a - 1)) + 2*b - 1))
        assert serial == commit(first, first, b, False)
        yield state, a, b, adjacent, serial, int(adjacent != serial), int(adjacent//2 != serial//2)


if __name__ == '__main__':
    rows = list(test())
    assert sum(r[-2] for r in rows) == 10
    assert sum(r[-1] for r in rows) == 4
    assert commit(2, 0, 0, False) == 2 and commit(1, 3, 1, False) == 1
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(('initial','first_taken','second_taken','adjacent','serial','value_diff','vote_diff'))
    out.writerows(rows)
