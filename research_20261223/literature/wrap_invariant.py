"""Finite checks of one bucket, independent of trace data or implementation code.

For each capacity Q the logical SQ window is (F,F+Q]. An address-ready
store can enter at any position. Retiring one store advances F, squash
may erase any subset, and a slot may be reused. Stale matches require
full live-slot verification. This models complete insertion and a single
address bucket, without bandwidth limitations, fragments or pending updates.
"""
from itertools import combinations


def rows(q, modulus):
    # y is (stored youngest - F) modulo modulus, represented as 1..modulus
    for y in range(1, modulus + 1):
        for n in range(3):
            for older in combinations(range(1, q), n):
                yield (y, *older)


def known(row, q):
    y, *older = row
    if y > q:
        return ()
    return (y,) + tuple(y - d for d in older if y > d)


def covered(row, q):
    ages = known(row, q)
    # A fourth or older active store is allowed only behind D.
    return set(ages) | (set(range(1, ages[-1])) if len(ages) == 3 else set())


def insert(row, q, serial):
    ages = sorted({*known(row, q), serial}, reverse=True)[:3]
    return (ages[0],) + tuple(ages[0] - x for x in ages[1:])


def check(q, modulus):
    assert modulus >= q
    n = 0
    for row in rows(q, modulus):
        # Checking the maximal allowed set implies all its subsets,
        # including arbitrary discarded/squashed/deferred instructions.
        live = covered(row, q)
        dec = (row[0] - 1 or modulus, *row[1:])
        need = {x - 1 for x in live if x > 1}
        if not need <= covered(dec, q):
            raise RuntimeError(('advance', row, live, dec, need))
        for x in range(1, q + 1):
            new = insert(row, q, x)
            if not (live | {x}) <= covered(new, q):
                raise RuntimeError(('insert', row, live, new, x))
        n += 1
    return n, n * (q + 1)


if __name__ == '__main__':
    for q in (2, 3, 4, 5, 8, 12, 16):
        for m in (q, q + 1, 2 * q, 4 * q):
            n, count = check(q, m)
            print(f'Q={q} M={m} rows={n} transitions={count} ok')
