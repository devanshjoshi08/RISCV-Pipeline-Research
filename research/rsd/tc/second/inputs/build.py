"""Regenerate full, unrelocated retire traces for the fixed 45-program grid."""
from pathlib import Path
import argparse
import csv
from hashlib import sha256
import io
import os
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
RSD = HERE.parents[2]
sys.path.insert(0, str(RSD/'tc/unseen'))
from audit import check_elf, table

GROUPS = [
    ('workloads', 'e12/branch_reference', 5),
    ('holdout', 'e12/branch_holdout', 6),
    ('extended', 'extended/branches', 7),
    ('unseen', 'unseen/branches', 8),
    ('tc/unseen', 'tc/unseen/branches', 11),
    ('tc/transfer', 'tc/transfer/branches', 8),
]


def references():
    for group, (name, path, size) in enumerate(GROUPS):
        b = table(RSD/(path+'.csv'))
        r = table(RSD/name/'reference.csv')
        assert len(b) == size and b.keys() == r.keys()
        for p, values in b.items():
            assert values['instructions'] == r[p]['instructions']
            yield group, p, values, r[p]['x0_through_x31']


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def install(path, content):
    if path.exists():
        assert path.read_bytes() == content, path
    else:
        path.write_bytes(content)


def generate(exe, out, images):
    seen = set()
    for group, p, b, expected in references():
        assert p not in seen
        seen.add(p)
        src = images[group]
        check_elf(src, p)
        assert digest(src/(p+'.hex')) == b['sha256'], p
        install(out/(p+'.hex'), (src/(p+'.hex')).read_bytes())
        rom, trace = out/(p+'.rom'), out/(p+'.trace')
        install(rom, (src/(p+'.rom')).read_bytes())
        target = out/(p+'.part')
        cmd = [exe, rom, target, b['instructions']]
        regs, counters = subprocess.check_output(cmd, text=True).splitlines()
        n, cond, jal, jalr, unknown = map(int, counters.split())
        assert regs.split() == expected.split(), (p, regs, expected)
        assert n == int(b['instructions'])-2 and cond == int(b['conditional']), (p, n, cond)
        assert jal == int(b['jal_before_goal']) and jalr == int(b['jalr_before_goal']), p
        assert unknown == (1174 if p == "libcsv" else 0), p
        assert target.stat().st_size == 24*n
        if trace.exists():
            assert digest(trace) == digest(target), p
            target.unlink()
        else:
            target.rename(trace)
        install(out/(p+'.regs'), (' '.join(regs.split())+'\n').encode())
        print(p, n, cond, unknown, flush=True)
        yield dict(program=p, group=GROUPS[group][0], instructions=n, conditional=cond,
                   jal_before_goal=jal, jalr_before_goal=jalr, traps=0, never_written_bytes_read=unknown,
                   hex_sha256=b['sha256'], rom_sha256=digest(rom), trace_sha256=digest(trace),
                   regs_sha256=digest(out/(p+'.regs')))
    assert len(seen) == 45


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', type=Path)
    parser.add_argument('images', type=Path, nargs=6)
    args = parser.parse_args()
    out = args.batch.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        exe = Path(d)/'ref'
        subprocess.run([os.getenv('CC', 'cc'), '-O2', '-std=c11', '-Wall', '-Wextra', '-Werror',
                        HERE/'reference.c', '-o', exe], check=True)
        rows = list(generate(exe, out, args.images))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    output = buf.getvalue().encode()
    install(out/'manifest.csv', output)
    if (HERE/'manifest.csv').exists():
        assert (HERE/'manifest.csv').read_bytes() == output


if __name__ == '__main__':
    main()
