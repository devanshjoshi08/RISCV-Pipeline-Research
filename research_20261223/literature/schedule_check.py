"""Independent small-instance check of capacity.cpp's fixed-job bounds.

For a common completion objective and fixed assignment of jobs to lanes, sort
each lane by release (a swap of inverted starts cannot delay its last finish).
This enumerates all assignments after quotienting symmetric machines.
"""
from itertools import combinations_with_replacement, product

LENGTHS = (13, 42, 170)


def exact(k, rows):
    states = {(0,) * k}
    for release, length in rows:
        states = {tuple(sorted(x[:i] + (max(release, x[i]) + length,) + x[i + 1:]))
                  for x in states for i in range(k) if not i or x[i] != x[i - 1]}
    return min(x[-1] for x in states)


def fifo(k, rows):
    ends = [0] * k
    for release, length in rows:
        i = ends.index(min(ends))
        ends[i] = max(ends[i], release) + length
    return max(ends)


def bounds(k, rows):
    volume = whole = split = total = 0
    count = [0] * len(LENGTHS)
    units = [0] * len(LENGTHS)
    for release, length in reversed(rows):
        total += length
        volume = max(volume, release + (total + k - 1) // k)
        for j, c in enumerate(LENGTHS):
            count[j] += length >= c
            units[j] += length // c
            if count[j]:
                whole = max(whole, release + c * ((count[j] + k - 1) // k))
                split = max(split, release + c * ((units[j] + k - 1) // k))
    return max(volume, whole), max(volume, split)


def main():
    cases = stronger = suboptimal = gap = split_gap = 0
    for n in range(1, 6):
        for times in combinations_with_replacement((0, 14, 73), n - 1):
            for lengths in product(LENGTHS, repeat=n):
                rows = tuple(zip((0,) + times, lengths))
                for k in range(1, 4):
                    old, split = bounds(k, rows)
                    optimum, placed = exact(k, rows), fifo(k, rows)
                    assert old <= split <= optimum <= placed
                    if len(set(lengths)) == 1:
                        assert old == optimum == placed
                    cases += 1
                    gap += old < optimum
                    split_gap += split < optimum
                    stronger += split > old
                    suboptimal += placed > optimum
    print(f"{cases=} {gap=} {split_gap=} {stronger=} {suboptimal=}")
    for durations in ((13, 42, 42), (13, 13, 170)):
        rows = tuple((0, t) for t in durations)
        print(durations, bounds(2, rows), exact(2, rows), fifo(2, rows))


if __name__ == "__main__":
    main()
