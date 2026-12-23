"""Exact enumeration of marked and fixed-order speculative sampling.

A small categorical denoiser has two labels at each masked position. Each
round makes one batched target call. No numerical sampling or clocks are
needed because event times are conditioned on and shared across methods.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from math import factorial

ZERO, ONE = F(0), F(1)
EMPTY = -1


def updated(state, mark):
    pos, val = mark
    assert state[pos] == EMPTY
    return state[:pos] + (val,) + state[pos+1:]


@lru_cache(None)
def target(state, pos):
    # Arbitrary context-sensitive rows, not required to be compatible
    # conditionals of any single joint model over clean tokens.
    h = 3 * pos + sum((i + 1) * (w + 1) * (5 + pos + i) for i, w in enumerate(state))
    return F((2*h+pos) % 9, 8)


def row(state, cache, position, mode, first):
    places = [i for i, val in enumerate(state) if val == EMPTY]
    # The biased control uses nonuniform draft positions and a uniform target.
    p, q = {}, {}
    weights = [i + 1 if mode in ('joint_skew', 'invalid_skew') else 1 for i in places]
    for i, w in zip(places, weights):
        if position is not None and i != position:
            continue
        pt = target(state, i)
        st = F(1, 2) if cache is None else target(cache, i)
        qt = F(7, 8)*st + F(1, 16)
        for v in (0, 1):
            p[i, v] = (pt if v else 1-pt) * (ONE if position is not None else F(1, len(places)))
            q[i, v] = (qt if v else 1-qt) * (ONE if position is not None else F(w, sum(weights)))
    assert sum(p.values()) == sum(q.values()) == 1
    return p, q


def round_law(state, cache, order, depth, mode, block):
    # Enumerate actual draft paths and their backward visit probabilities.
    # In the sequential baseline instead stop each path at first rejection.
    out = defaultdict(F)

    def descend(at, history, mass, z, visits):
        j = len(history)
        p, q = row(at, cache, order[j] if order else None, mode, j == 0)
        for x, proposal in q.items():
            if not proposal:
                continue
            new_history = history + (x,)
            state_next = updated(at, x)
            if not block:
                accepted = mass * min(p[x], proposal)
                if accepted:
                    if j+1 == depth:
                        out[new_history, j+1, at] += accepted
                    else:
                        descend(state_next, new_history, accepted, ONE, ())
                rejected = mass * max(ZERO, proposal-p[x])
                if rejected:
                    positive = {y:max(ZERO,py-q[y]) for y,py in p.items()}
                    total = sum(positive.values())
                    for y, res in positive.items():
                        if res:
                            out[history+(y,), j, at] += rejected * res / total
                continue
            prefix = min(ONE, z * p[x] / proposal)
            rows = visits + ((at, history, z, p, q),)
            weight = mass * proposal
            if j+1 < depth:
                descend(state_next, new_history, weight, prefix, rows)
                continue
            if prefix:
                out[new_history, depth, at] += weight * prefix
            remaining = weight * (1-prefix)
            for anchor, before, carry, pa, qa in reversed(rows):
                if not remaining:
                    break
                correction = {y:max(ZERO,carry*py-qa[y]) for y,py in pa.items()}
                denom = (1-carry)+sum(correction.values())
                assert denom > 0
                for y, v in correction.items():
                    if v:
                        out[before+(y,), len(before), anchor] += remaining * v / denom
                remaining = remaining * (1-carry) / denom
            assert not remaining
    descend(state, (), ONE, ONE, ())
    assert sum(out.values()) == 1
    return out


def order_mass(order, skew=False):
    if not skew:
        return F(1, factorial(len(order)))
    mass = ONE
    for i, pos in enumerate(order):
        mass *= F(pos+1, sum(x+1 for x in order[i:]))
    return mass


def law(m, k, mode, block, count=None):
    if count is None:
        count = m

    @lru_cache(None)
    def solve(state, cache, schedule, left):
        if left == 0:
            return {((), ()):ONE}
        depth = min(left, k)
        result = defaultdict(F)
        for (blockmarks, accepted, anchor), weight in round_law(state, cache, schedule, depth, mode, block).items():
            after = state
            for mark in blockmarks:
                after = updated(after, mark)
            step = len(blockmarks)
            assert anchor == updated_prefix(state, blockmarks[:-1])
            if mode == 'wrong_cache':
                anchor = state
            for (later, endpoints), extra in solve(after, anchor, schedule[step:], left-step).items():
                result[blockmarks+later, ((step, accepted),)+endpoints] += weight * extra
        return result

    initial = (EMPTY,)*m
    if mode in ('joint', 'joint_skew'):
        return solve(initial, None, (), count)
    merged = defaultdict(F)
    for perm in permutations(range(m)):
        w = order_mass(perm, mode == 'invalid_skew')
        for key, delta in solve(initial, None, perm, count).items():
            merged[key] += w * delta
    return merged


def updated_prefix(state, marks):
    for mark in marks:
        state = updated(state, mark)
    return state


def emitted(out):
    law = defaultdict(F)
    for (marks, endpoints), w in out.items():
        law[marks] += w
    return dict(law)


def direct(m, count):
    result = defaultdict(F)
    def visit(state, history, mass):
        if len(history) == count:
            result[history] += mass
            return
        for pos, v in enumerate(state):
            if v == EMPTY:
                a = target(state, pos)
                for t, wt in enumerate((1-a, a)):
                    if wt:
                        visit(updated(state, (pos, t)), history+((pos,t),), mass * wt / state.count(EMPTY))
    visit((EMPTY,)*m, (), ONE)
    return dict(result)


def tv(a, b):
    assert sum(a.values()) == sum(b.values()) == ONE
    return sum(abs(a.get(key,ZERO)-b.get(key,ZERO)) for key in a.keys() | b.keys()) / 2


def main():
    print('m,events,K,block,mode,atoms,trajectory_TV,events_and_flags_TV,target_calls')
    for m, count in [(3,3),(4,3),(4,4)]:
        exact = direct(m, count)
        for k in range(1, min(count, 3)+1):
            for block in (False, True):
                ref = law(m, k, 'joint', block, count)
                for mode in ('joint', 'fixed', 'wrong_cache', 'joint_skew', 'invalid_skew'):
                    candidate = ref if mode=='joint' else law(m, k, mode, block, count)
                    mismatch = tv(exact, emitted(candidate))
                    extended = tv(ref, candidate)
                    assert (mismatch != 0) == (mode == 'invalid_skew')
                    if mode in ('fixed','joint'):
                        assert extended == 0
                    calls = sum(len(flags)*w for (_,flags),w in candidate.items())
                    print(m,count,k,int(block),mode,len(candidate),mismatch,extended,calls,sep=',')


if __name__ == '__main__':
    main()
