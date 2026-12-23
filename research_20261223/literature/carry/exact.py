"""Finite state enumeration of block verification, including cross-round carries.

Run python3 -B exact.py from this directory. Only the standard library is used.
All target outputs, proposal prefixes, first corrections, and retained suffixes
are integrated with rational arithmetic. The target scores all remaining rows
in a round. All rows beyond the horizon are ignored, including any bonus.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from random import Random

ZERO, ONE = F(0), F(1)
MODES = ('fused', 'posterior', 'fresh', 'old', 'wrong_post', 'leaked_row')


def norm(values):
    seq = tuple(values)
    return tuple(x / sum(seq) for x in seq)


def delta(i, n=3):
    return tuple(F(i == j) for j in range(n))


def residual(a, b):
    return tuple(max(ZERO, r - s) for r, s in zip(a, b))


def categorical(p):
    for j, v in enumerate(p):
        if v:
            yield j, v


def mrs(q, p, x):
    assert q[x] > 0
    keep = min(ONE, p[x] / q[x])
    if keep:
        yield x, keep
    if keep < 1:
        for y, w in categorical(norm(residual(p, q))):
            yield y, (1 - keep) * w


def local(mode, q, p, z, x):
    """Conditional on backward traversal reaching this position."""
    zp = tuple(z * v for v in p)
    a, c = residual(q, zp), residual(zp, q)
    assert a[x] > 0
    if mode in ('fused', 'wrong_post'):
        go = max(ZERO, q[x] - p[x]) / a[x]
        if go < 1 and mode == 'fused':
            yield False, x, 1 - go
        end = ZERO
        if go:
            d = residual(p, q)
            for y, w in categorical(norm(d)):
                take = c[y] / d[y]
                if take:
                    yield True, y, go * w * take
                    end += go * w * take
                if take < 1 and mode == 'fused':
                    yield False, y, go * w * (1 - take)
        if mode == 'wrong_post' and end < 1:
            # Invalid control: the fused verifier reaches STOP with a different
            # conditional law, so the conventional posterior cannot be assumed.
            for y, w in mrs(norm(a), p, x):
                yield False, y, (1 - end) * w
    else:
        for y, w in categorical(c):
            yield True, y, w / sum(a)
        if z < 1:
            if mode == 'fresh':
                source = categorical(p)
            elif mode == 'posterior':
                source = mrs(norm(a), p, x)
            else:
                assert mode == 'old'
                source = mrs(q, p, x)
            for y, w in source:
                yield False, y, (1 - z) / sum(a) * w


def paths(model, n, prefix=(), qs=(), weight=ONE):
    if len(prefix) == n:
        yield prefix, qs, weight
        return
    q = model(prefix)
    assert sum(q) == 1 and min(q) >= 0
    for y, v in categorical(q):
        yield from paths(model, n, prefix + (y,), qs + (q,), weight * v)


def outcomes(mode, ctx, x, q, p):
    """Yield committed prefix, retained suffix, and conditional probability."""
    z = [ONE]
    for v, a, b in zip(x, q, p):
        assert a[v] > 0
        z.append(min(ONE, z[-1] * b[v] / a[v]))
    if z[-1]:
        yield ctx + x, (), (), z[-1]

    def visit(i, suffix, scale):
        if not scale:
            return
        assert i >= 0
        action = mode
        if mode == 'leaked_row':
            # The next cached target row can reveal the current proposed token.
            # Choosing a mathematically valid transport this way breaks its law.
            action = 'fused' if i+1 < len(x) and p[i+1][1] > F(1,2) else 'posterior'
        for end, y, w in local(action, q[i], p[i], z[i], x[i]):
            if end:
                assert y != x[i]
                yield ctx + x[:i] + (y,), suffix, p[i+1:], scale * w
            else:
                yield from visit(i - 1, (y,) + suffix, scale * w)

    yield from visit(len(x) - 1, (), 1 - z[-1])


def run(mode, target, drafter, n):
    states = defaultdict(F)
    for x, q, w in paths(drafter, n):
        states[(), x, q] += w
    law, first, count = defaultdict(F), defaultdict(F), defaultdict(F)
    equal = pos1 = ZERO
    for step in range(1, n+1):
        nxt = defaultdict(F)
        for (ctx, x, q), a in states.items():
            p = tuple(target(ctx + x[:i]) for i in range(len(x)))
            total = ZERO
            for done, carry, qnew, scale in outcomes(mode, ctx, x, q, p):
                total += scale
                assert len(done) > len(ctx) and len(done) + len(carry) == n
                if step == 1:
                    first[done] += a * scale
                    if len(done) == 1 and len(carry):
                        pos1 += a * scale
                        if x[1] == carry[0]:
                            equal += a * scale
                if carry:
                    nxt[done, carry, qnew] += a * scale
                else:
                    law[done] += a * scale
                    count[step] += a * scale
            assert total == 1
        states = nxt
    assert not states and sum(law.values()) == 1
    truth = {x: w for x, _, w in paths(target, n)}
    tv = sum(abs(truth.get(x, ZERO) - law.get(x, ZERO)) for x in law.keys() | truth.keys()) / 2
    expected = sum(k * v for k, v in count.items())
    if mode in MODES[:3]:
        assert tv == 0
    return tv, expected, equal / pos1 if pos1 else None, first


def example(inverted):
    def target(h):
        if not h:
            return (F(2,3), F(1,3), ZERO)
        if len(h) == 1:
            return (F(1,8), F(1,2), F(3,8))
        if len(h) == 2:
            return delta(0 if inverted and h == (1, 1) else h[1])
        return delta(0)
    def drafter(h):
        if not h:
            return delta(0)
        if len(h) == 1:
            return (F(7,16), F(1,2), F(1,16))
        return target(h)
    return target, drafter


def generated(seed, n, width=2):
    rng = Random(seed)
    def make():
        @lru_cache(None)
        def model(h):
            # Compute all laws up front. They remain fixed in later rounds.
            if width > 2:
                return norm(F(rng.randint(1, 8)) for _ in range(width))
            u = F(rng.randint(1, 8), 9)
            return (u, 1 - u)
        list(paths(model, n))
        return model
    return make(), make()


def main():
    print('example mode exact_TV mean_calls row2_survival_given_row1_correction')
    for inverted in [False, True]:
        a, b = example(inverted)
        rows = {k: run(k, a, b, 4) for k in MODES}
        assert all(r[-1] == rows['fused'][-1] for k, r in rows.items() if k != 'leaked_row')
        for k, r in rows.items():
            print('invert' if inverted else 'copy', k, *r[:3])
        assert rows['fused'][2] == F(5, 8)
        assert rows['posterior'][2] == F(89, 200)
        gap = rows['posterior'][1] - rows['fused'][1]
        assert gap == (-1 if inverted else 1) * F(3, 50)
    panel(2)
    panel(3)


def panel(width):
    bad = defaultdict(int)
    flags = defaultdict(int)
    for seed in range(36):
        n = 4 if seed < 30 or width > 2 else 5
        a, b = generated(seed, n, width)
        rows = {k: run(k, a, b, n) for k in MODES}
        assert all(r[-1] == rows['fused'][-1] for k, r in rows.items() if k != 'leaked_row')
        for k, r in rows.items():
            bad[k] += int(r[0] != 0)
        d = rows['posterior'][1] - rows['fused'][1]
        flags['better' if d > 0 else 'worse' if d < 0 else 'same'] += 1
    print('nonzero_TV_in_36_fixed_models_width', width, dict(bad))
    print('mean_calls_fused_vs_posterior', dict(flags))


if __name__ == '__main__':
    main()
