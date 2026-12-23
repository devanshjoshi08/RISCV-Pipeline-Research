"""Synthetic fixed-path sensitivity of branches/budget.h, no workload estimate.

Each normal conditional branch contributes two packed history bits. Only its
older bit depends on direction. Fix the same instruction stream and path hash,
e.g. a conditional skipping a straight-line block. Enumerate one or two
direction differences affecting each representative length. A false veto is
a pair of compact matches despite a mismatch at this destination's full key.
"""
import csv
import sys
from collections import Counter

REPS = (2, 6, 9, 11, 13, 15, 17, 19, 21, 24, 26, 28, 32)
LENS = (6, 12, 26, 37, 54, 78, 112, 161, 232, 335, 482, 695, 1444)


def fold(bits, width):
    value = 0
    while bits:
        value ^= bits
        bits >>= width
    return value & ((1 << width) - 1)


def changes(rep, age, variant):
    """XOR differences for flipping one input bit at zero-based age."""
    if rep < 0 or age >= LENS[rep]:
        return 0, 0
    bank = REPS[rep]
    width = 14 if bank >= 13 else 10
    tag = (1 << (age % width)) ^ (2 << (age % (width - 1)))
    raw_index = 1 << (age % 11)
    index = raw_index if bank & 1 else raw_index ^ (tag & 2047)
    exact = (index << 16) | tag
    size = 5 if rep else 7
    if variant == "original":
        return exact, fold(exact, size)
    # Equivalent to rotating the folded tag one position every other length.
    return exact, fold(raw_index << 16, size) ^ fold(tag << (rep % 2), size)


def pairs(items):
    return sum(k * (k - 1) // 2 for k in Counter(items).values())


def check_folds():
    """Validate against folded_history::update for one arrival and expiry."""
    for rep, length in enumerate(LENS):
        for width in (11, 14 if REPS[rep] >= 13 else 10,
                      13 if REPS[rep] >= 13 else 9):
            value = 0
            for age in range(length + 1):
                value = (value << 1) ^ int(age == 0)
                value ^= int(age == length) << (length % width)
                value ^= value >> width
                value &= (1 << width) - 1
                assert value == ((1 << (age % width)) if age < length else 0)


def screen(rep, variant):
    signatures = []
    for age in range(1, LENS[rep], 2):
        full, short = changes(rep, age, variant)
        _, prev = changes(rep - 1, age, variant)
        assert full
        signatures.append((short, prev, full))
    compact = [s[:2] for s in signatures]
    one = compact.count((0, 0))
    if variant == "alternate":
        assert one == 0
    return len(signatures), one, pairs(compact) - pairs(signatures)


if __name__ == "__main__":
    check_folds()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("bank", "bits", "variant", "positions", "one_flip", "two_flips"))
    for i, bank in enumerate(REPS):
        for design in ("original", "alternate"):
            out.writerow((bank, LENS[i], design, *screen(i, design)))
