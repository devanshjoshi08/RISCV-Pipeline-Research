#!/usr/bin/env python3
"""Exact signed error envelopes for pooling versus a binary partition."""
from itertools import product
import sys

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def transition(h, s, b, y):
    c, a, d = s
    child = d if b else a
    g = int((child >= h) != y) - int((c >= h) != y)
    def update(z):
        return min(z + 1, 2*h - 1) if y else max(z - 1, 0)
    return (update(c), a if b else update(a), update(d) if b else d), g


def potential(h, s):
    c, a, d = s
    return max(max(a + 1 - h, 0) + max(d + 1 - h, 0) - 2*max(c + 1 - h, 0),
               max(h - a, 0) + max(h - d, 0) - 2*max(h - c, 0))


def deficit(s):
    _, a, d = s
    return max(0, min(a, d) - 1, 2 - max(a, d))


def extrema(edges, lo, hi):
    return ({s: min(g + lo[t] for t, g in moves) for s, moves in edges.items()},
            {s: max(g + hi[t] for t, g in moves) for s, moves in edges.items()})


def witness(h, q, n, upper):
    # Requests are ordered pairs (child, outcome). Construct at q < h, reflect if needed.
    flip = int(q >= h)
    p = q + 1 - h if flip else h - q
    if not upper:
        seq = [(0, 1)]*p + [(1, 0), (0, 1)]*n
    elif h == 1:
        seq = [(0, 1), (1, 1), (0, 0), (1, 0)]*n
    else:
        reps = max(0, (n - 2*p)//2)
        seq = [(0, 1)]*p + [(1, 1)] + [(0, 0), (0, 1)]*reps
        seq += [(1, 1)]*(p - 1) + [(0, 0)]
    return [(b, y ^ flip) for b, y in seq[:n]]


def independent_worst(h, n):
    if h == 1:
        seq = [(0, 0), (1, 0)] + witness(1, 0, n, True)
    else:
        reps = max(0, (n - 2*h)//2)
        seq = [(0, 0)]*h + [(0, 1), (0, 0)]*reps + [(1, 0)]*h + [(0, 0)]
    return seq[:n]


def run(h, s, n, path):
    assert len(path) == n
    total = 0
    for b, y in path:
        s, g = transition(h, s, b, y)
        total += g
    return total


def check(h):
    edges = {s: [transition(h, s, b, y) for b, y in product(range(2), repeat=2)]
             for s in product(range(2*h), repeat=3)}
    v = {s: potential(h, s) for s in edges}
    for s, moves in edges.items():
        assert 0 <= v[s] <= 2*h
        step = max(2*g - 1 + v[t] for t, g in moves)
        assert step <= v[s]
        if h == 2:
            assert step == v[s]
            assert min(1 + g + deficit(t) for t, g in moves) == deficit(s)

    lo = hi = dict.fromkeys(edges, 0)
    last = 4*h + 5
    for n in range(last + 1):
        if h == 2:
            # The two identities above extend these base cases to every larger n.
            assert all(hi[s] == (n + v[s])//2 for s in edges) == (n >= 3)
            assert all(lo[s] == -n + deficit(s) for s in edges) == (n >= 5)
        assert min(lo.values()) == -n
        assert max(hi.values()) == min(n, n//2 + h)
        assert run(h, (0, 2*h-1, 2*h-1), n, independent_worst(h, n)) == max(hi.values())
        assert run(h, (h-1, 2*h-1, 0), n, ([(0, 1), (1, 0)]*n)[:n]) == -n
        for q in range(2*h):
            s = (q, q, q)
            residual = max(0, n - max(h - q, q + 1 - h))
            assert lo[s] == -residual
            assert hi[s] == min(n//2, residual)
            for upper, optimum in ((False, lo[s]), (True, hi[s])):
                assert run(h, s, n, witness(h, q, n, upper)) == optimum
        if n < last:
            lo, hi = extrema(edges, lo, hi)
    print(f"H={h} states={len(edges)} edges={4*len(edges)} DP horizons=0..{last} OK")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python3 -B check.py")
    for width in (1, 2, 3, 4, 5, 8):
        check(width)
    print("H=2 exact all-state Bellman certificates verified for every horizon >=3 (max), >=5 (min)")
