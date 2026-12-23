"""Read-only DPC4 prefix check. No complete opcodes or addresses inferred.

A signature covers a dynamic run from the instruction after a taken branch
through the next taken branch, with >=16 instructions and >=4 read operands.
Record relative PCs, all branch and register bytes, and read/write slot masks.
Exact tuple keys drive all counts. Short digests are output identifiers only.
"""
import collections
import csv
import gzip
import hashlib
from pathlib import Path
import struct
import sys

BASE = Path(__file__).resolve().parents[1]
DIR = BASE / 'scratch/traces/frontier_ai'
REC = struct.Struct('<Q8s6Q')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 65536
# Post hoc check of two observed 16-instruction bodies. This does not
# assume a specific opcode, model, compiler, or actual load width.
SHAPES = {'630b9ff8e4619947': 16, '4e024454192c77a1': 32}


def normalized(block):
    def reg(r):
        return r - 32 if 155 <= r <= 160 else r
    return tuple((ops[:2], tuple(map(reg, ops[2:4])),
                  tuple(reg(x) for x in ops[4:] if x and x != 187), occupied)
                 for _, ops, occupied in block)


def scan(path):
    with gzip.open(path, 'rb') as f:
        payload = f.read(N * REC.size)
    assert len(payload) == N * REC.size
    reads = writes = high = wide = run_reads = 0
    active = False
    start = 0
    run = []
    addresses = []
    paired = collections.Counter()
    patterns = {}
    weight = collections.Counter()
    for pc, ops, *memory in REC.iter_unpack(payload):
        high += pc >= 2 ** 32
        occupied = 0
        for i, x in enumerate(memory):
            if x:
                occupied |= 1 << i
                wide += x >= 2 ** 32
        writes += (occupied & 3).bit_count()
        nread = (occupied >> 2).bit_count()
        reads += nread
        if active:
            if not run:
                start = pc
            run.append((pc - start, ops, occupied))
            addresses.extend(x for x in memory[2:] if x)
            run_reads += nread
        if ops[0] and ops[1]:
            if len(run) >= 16 and run_reads >= 4:
                block = tuple(run)
                weight[block] += run_reads
                if block not in patterns:
                    patterns[block] = SHAPES.get(label(block))
                step = patterns[block]
                if step:
                    paired['shape'] += run_reads
                    assert len(addresses) == 8
                    a, b = addresses[:2]
                    if all(addresses[i] == a + k * step and addresses[j] == b + k * step
                           for k, (i, j) in enumerate(zip((0, 3, 5, 6), (1, 2, 4, 7)))):
                        paired['stride'] += run_reads
            active = True
            run.clear()
            addresses.clear()
            run_reads = 0
    return weight, reads, writes, high, wide, paired


def label(block):
    return hashlib.sha256(repr(block).encode('ascii')).hexdigest()[:16]


def main():
    samples = {}
    groups = collections.defaultdict(set)
    for filename in ('first.csv', 'second.csv'):
        with (BASE / 'frontier/ai' / filename).open() as manifest:
            for r in csv.DictReader(manifest):
                name = r['name']
                key = (name, 1 if filename == 'first.csv' else 2)
                assert key not in samples
                samples[key] = scan(DIR / r['path'])
                for block in samples[key][0]:
                    groups[block].add(name)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('name sample n reads writes highpc wideEA eligible shared_other_name dominant bodylen dominant_reads seen_also shape stride'.split())
    labels = {label(b) for b in groups}
    assert len(labels) == len(groups)
    assert set(SHAPES) <= labels
    assert len({normalized(b) for b in groups if label(b) in SHAPES}) == 1
    for (name, sample), (weight, reads, writes, high, wide, paired) in sorted(samples.items()):
        best, amount = weight.most_common(1)[0] if weight else ((), 0)
        similar = sum(n for b, n in weight.items() if groups[b] - {name})
        others = sorted(groups.get(best, set()) - {name})
        out.writerow([name, sample, N, reads, writes, high, wide, sum(weight.values()),
                      similar, label(best) if best else '', len(best), amount, '|'.join(others),
                      paired['shape'], paired['stride']])


if __name__ == '__main__':
    main()
