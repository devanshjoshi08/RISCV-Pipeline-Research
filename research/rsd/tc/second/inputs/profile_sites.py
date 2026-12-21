"""Rebuild independent per-PC outcome totals from the checked retire traces."""
from collections import Counter
import csv
from pathlib import Path
import struct
import sys
from build import HERE, digest, table


# These diagnostics were chosen after looking at site movements.
# A stride applies only between consecutive visits inside a template block.
EXAMPLES = {
    ('cover', 5860): ('1'*118+'0', 686, 1),
    ('duff', 6164): ('1'*99+'0', 623, 1),
    ('expint', 6076): ('0'*98+'1', 333, None),
    ('gsm_dec', 7348): ('1'*39+'0', 80, 2),
    ('gsm_dec', 8244): ('0'*7+'1', 3120, 6),
}


def profiles(batch):
    for p, r in table(HERE/'manifest.csv').items():
        path = batch/(p+'.trace')
        assert digest(path) == r['trace_sha256']
        sites, prior, ordinal = {}, 0, 0
        intervals, last = Counter(), {}
        for pc, w, nxt, rd, value, flags in struct.iter_unpack('<6I', path.read_bytes()):
            if not (flags & 1):
                continue
            assert w & 127 == 0x63 and flags in (1, 3) and not rd and not value
            taken = flags >> 1
            offset = ((w>>7)&30) | ((w>>20)&2016) | ((w&128)<<4) | ((w>>31)<<12)
            target = pc + (offset if offset < 4096 else offset-8192)
            assert target != pc+4 and nxt == (target if taken else pc+4)
            if pc not in sites:
                sites[pc] = dict(program=p, pc=pc, word=f'{w:08x}', target=target, count=0,
                                 taken=0, period12_at32=0, period12_at64=0)
            row = sites[pc]
            row['count'] += 1
            row['taken'] += taken
            diff = prior ^ (prior >> 12)
            row['period12_at32'] += ordinal >= 32 and not (diff & ((1<<20)-1))
            row['period12_at64'] += ordinal >= 64 and not (diff & ((1<<52)-1))
            prior = ((prior << 1) | taken) & ((1<<64)-1)
            if (p, pc) in EXAMPLES:
                template, repeats, stride = EXAMPLES[p, pc]
                phase = (row['count']-1) % len(template)
                assert taken == int(template[phase])
                if phase and stride:
                    assert ordinal - last[pc] == stride
                if p == 'gsm_dec' and pc == 8244 and pc in last:
                    intervals[ordinal-last[pc]] += 1
                last[pc] = ordinal
            ordinal += 1
        assert ordinal == int(r['conditional']), p
        if p == 'gsm_dec':
            assert intervals[6] == 21840 and intervals[7] == 3040
        for (example, pc), (word, times, stride) in EXAMPLES.items():
            if example == p:
                assert sites[pc]['count'] == len(word)*times
        for pc in sorted(sites):
            yield sites[pc]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = list(profiles(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
