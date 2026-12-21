#!/usr/bin/env python3
"""Finite certificates for the three short SoomRV keys. No RTL or trace required."""
from collections import Counter
from itertools import combinations
import sys

if not __debug__:
    raise SystemExit("Enable assertions")

ROW, TAG = 1 << 7, 1 << 16  # packed value = (tag << 8) | row
Q = ROW ^ TAG
WIRES = tuple(1 << j for j in range(17))
MODES = ("raw", "repeat", "older", "tag", "row", "two", "placebo")


def native(w, x):
    k = 0
    for j in range(w):
        a = (x >> j) & 1
        b = (x >> ((j + 1) % w)) & 1
        k ^= a << (j % 8)
        k ^= (a ^ b) << (8 + j % 9)
    return k


def pc(a):
    # a is the 31-bit halfword address. The loop processes three complete bytes.
    return ((a ^ (a >> 8) ^ (a >> 16)) & 255) | ((a & 511) << 8)


def parity(n):
    return bin(n).count("1") & 1


def checks(w, k):
    r, t = k & 255, k >> 8
    if w == 16:
        return 2 * parity(t) + parity(k & 0x055fe)
    x = r & ((1 << w) - 1)
    circular = (x >> 1) | ((x & 1) << (w - 1))
    return ((r >> w) << 9) | (t ^ x ^ circular)


def selected(w, k):
    if w == 16:
        return checks(w, k)
    p = (k >> 16) & 1
    s = (k >> 7) & 1
    if w == 8:
        s ^= ((k >> 15) ^ k) & 1
    return 2 * p + s


def unmask(k, ps):
    return k ^ (TAG if ps & 2 else 0) ^ (ROW if ps & 1 else 0)


def effective(w, x, y):
    e, u, d = int(x == y), y & 1, (x ^ (x >> 1)) & 1
    return (0, e * Q, u * Q, e * TAG, e * ROW, e * TAG ^ u * ROW, d * Q)


def alias_witness(mask, flags, preimage):
    """Construct legal histories for a hidden change in one or both wires."""
    x = 65535 if flags == 3 else 0
    y = x if flags & 2 else 1
    other = preimage[mask]
    assert native(16, x) == 0 and native(16, other) == mask
    assert flags == 2 * int(x == y) + (y & 1)
    assert other != 0  # (other,0) has flags 00
    return x | y << 16, other


def verify_wires(w, preimage):
    # Test all possible XOR masks, without assuming that the chosen checks are complete.
    for v in range(1 << 17):
        assert (v in preimage) == (checks(w, v) == 0)
    syndromes = {checks(w, m) for m in WIRES}
    assert len(syndromes - {0}) == (3 if w == 16 else 17)
    bad = [m for m in WIRES if checks(w, m) == 0]
    assert bad == ([1] if w == 16 else [])
    for m in bad:
        assert alias_witness(m, 2, preimage) == (0, 0x5455)
        assert alias_witness(m, 1, preimage) == (0x10000, 0x5455)

    ok = 0
    for a, b in combinations(WIRES, 2):
        sa, sb = checks(w, a), checks(w, b)
        if sa and sb and sa != sb:
            assert all(m not in preimage for m in (a, b, a ^ b))
            ok += 1
        else:
            assert w == 16
            flags = 2 if not sa else 1 if not sb else 3
            m = (a if flags & 2 else 0) ^ (b if flags & 1 else 0)
            x, y = alias_witness(m, flags, preimage)
            assert native(w, x) ^ m == native(w, y)
    assert ok == (83 if w == 16 else 136)
    print(f"W={w:2d} raw={len(preimage):5d} single={17-len(bad):2d}/17 pair={ok:3d}/136")


def check_pc(support):
    # Full W=16 supports are subspaces after PC subtraction, including the placebo.
    # A translate intersects its original iff the difference is a member.
    for v in range(1 << 17):
        p, s = divmod(checks(16, v), 2)
        l = parity(v & (TAG | 3))
        assert (v in support["raw"]) == (p == s == 0)
        assert (v in support["tag"]) == (s == 0)
        assert (v in support["row"]) == (p == 0)
        assert (v in support["repeat"]) == (p == s)
        assert (v in support["two"])
        assert (v in support["placebo"]) == (p == s and l == 0)
    assert support["repeat"] == support["older"]
    for a, ps in ((0x8, 3), (0x10, 2), (0x200, 1), (0x600, 0)):
        assert checks(16, pc(a)) == ps
    assert pc(0x8) in support["placebo"] and pc(0x600) not in support["placebo"]


def check(w):
    keys = [native(w, x) for x in range(1 << w)]
    preimage = {k: x for x, k in reversed(list(enumerate(keys)))}
    assert len(preimage) == 1 << min(w, 15)
    assert [x for x, k in enumerate(keys) if not k] == ([0, 65535] if w == 16 else [0])
    verify_wires(w, preimage)

    support = {name: set() for name in MODES}
    freq = Counter()
    for x, k in enumerate(keys):
        # Holding x fixed, y=x, y=x^1 and y=x^2 exhaust (e,u). Count all possible y.
        assert selected(w, k) == 0
        assert ((x ^ (x >> 1)) & 1) == parity(k & (TAG | 3))
        for y, count in ((x, 1), (x ^ 1, 1 << (w - 1)), (x ^ 2, (1 << (w - 1)) - 1)):
            e, u, d = int(y == x), y & 1, (x ^ (x >> 1)) & 1
            flags = 2 * e + u
            freq[(k, flags)] += count
            vals = effective(w, x, y)
            for mode, ps, mask in zip(MODES, (0, 3*e, 3*u, 2*e, e, flags, 3*d), vals):
                enc = k ^ mask
                assert selected(w, enc) == ps and unmask(enc, ps) == k
                support[mode].add(enc)
    assert sum(freq.values()) == 1 << (2 * w)
    for k, x in preimage.items():
        got = [freq[(k, j)] for j in range(4)]
        if w == 16:
            assert got == [65535, 65535, 1, 1]
        else:
            half = 1 << (w - 1)
            expected = [half, half, 0, 0]
            expected[x & 1] -= 1
            expected[2 + (x & 1)] += 1
            assert got == expected

    assert support["repeat"] == support["older"]
    for mode, values in support.items():
        mult = 1 if mode in ("raw", "placebo") else 2
        if mode == "two":
            mult = 4 if w == 16 else 3
        assert len(values) == mult * len(preimage)
        rows = Counter(k & 255 for k in values)
        n = 256 if w > 4 else (32 if mode in ("repeat", "older", "row", "two") else 16)
        assert len(rows) == n
        hist = Counter(rows.values())
        assert hist == ({1: 16, 2: 16} if w == 4 and mode == "two" else {len(values)//n: n})
        print(f"  {mode:7s} keys={len(values):6d} rows={len(rows):3d} tags/row={sorted(hist)}")
    if w == 16:
        check_pc(support)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python3 -B check.py")
    for width in (4, 8, 16):
        check(width)
    print("All masks, legal flags, key inverses, row counts and W=16 PC supports verified.")
