"""Check the frozen E23 image references against a rebuild and its stock RTL run."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open() as f:
        rows = list(DictReader(f))
    out = {r['program']:r for r in rows}
    assert len(out) == len(rows), path
    return out


def audit(batch, stock):
    reference, manifest, branches, attempts = (
        read(batch/f) for f in ['reference.csv','manifest.csv','branches.csv','attempts.csv'])
    control = read(stock/'stock.csv')
    first = read(HERE/'attempts-first.csv')
    programs = list(reference)
    assert len(programs) == 8
    assert all(list(d) == programs for d in [manifest, branches, attempts, control, first])
    assert [p for p in first if first[p]['status'] != 'PASS'] == ['stringsearch1']
    for f in ['reference.csv','manifest.csv','branches.csv','attempts.csv']:
        assert (batch/f).read_bytes() == (HERE/f).read_bytes(), f
    assert (stock/'stock.csv').read_bytes() == (HERE/'stock.csv').read_bytes()
    for p, r in reference.items():
        m, b, a, s = manifest[p], branches[p], attempts[p], control[p]
        assert a['status'] == s['status'] == 'PASS', p
        assert r['a0'] == s['a0'] == '600d0001' and r['corrupt_a0'] == '00000000', p
        assert int(s['registers']) == 32 and s['pc'] == '00001004', p
        count = int(a['single_body'])
        assert int(m['repetitions']) == int(a['repetitions']) == max(1,(400000+count//2)//count)
        assert s['instructions'] == m['instructions'] == b['instructions'] == r['instructions'], p
        assert r['body_instructions'] == m['body_instructions'], p
        assert 0 < int(m['branch_sites']) <= int(m['conditional_branches']) <= int(b['conditional'])
        image = (batch/(p+'.hex')).read_bytes()
        assert image == (stock/p/'code.hex').read_bytes(), p
        assert sha256(image).hexdigest() == b['sha256'] == m['hex_sha256'] == s['sha256'], p
        rom = b''.join(bytes.fromhex(line)[::-1] for line in image.decode().splitlines())
        assert len(rom) == 65536 and rom == (batch/(p+'.rom')).read_bytes()
        regs = r['x0_through_x31'].split()+['00001004']
        assert len(regs) == 33 and (batch/(p+'.regs')).read_text().split() == regs
        actual = (stock/p/'reg.out.hex').read_text().split()[:33]
        assert [int(x,16) for x in actual] == [int(x,16) for x in regs], p
    print(f'{len(programs)} images match the archived references and stock RTL')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('batch', type=Path)
    parser.add_argument('stock', type=Path)
    args = parser.parse_args()
    audit(args.batch, args.stock)
