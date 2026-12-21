"""Check the manifest offline, optionally repeat Unicorn on regenerated files."""
from pathlib import Path
import argparse
import csv
import io
import os
import re
import subprocess
import tempfile
from hashlib import sha256
from build import HERE, references, digest, table, GROUPS

if not __debug__:
    raise RuntimeError('Enable assertions')


def check(path=None):
    names = list(references())
    manifest = table(HERE/'manifest.csv')
    assert len(names) == len(manifest) == 45 and list(manifest) == [p for _, p, _, _ in names]
    for field in ('hex_sha256', 'rom_sha256', 'trace_sha256'):
        values = {r[field] for r in manifest.values()}
        assert len(values) == 45 and all(re.fullmatch('[0-9a-f]{64}', v) for v in values)
    if path:
        assert (path/'manifest.csv').read_bytes() == (HERE/'manifest.csv').read_bytes()
    for i, p, b, regs in names:
        r = manifest[p]
        assert r['group'] == GROUPS[i][0] and r['hex_sha256'] == b['sha256'] and int(r['traps']) == 0
        assert int(r['instructions']) == int(b['instructions'])-2
        for k in ('conditional', 'jal_before_goal', 'jalr_before_goal'):
            assert r[k] == b[k]
        assert sha256((' '.join(regs.split())+'\n').encode()).hexdigest() == r['regs_sha256']
        assert int(r['never_written_bytes_read']) == (1174 if p == 'libcsv' else 0)
        if path:
            for ext in ('hex', 'rom', 'trace', 'regs'):
                assert digest(path/(p+'.'+ext)) == r[ext+'_sha256'], (p, ext)
            words = (path/(p+'.hex')).read_text().split()
            assert len(words) == 4096 and all(len(w) == 32 for w in words)
            assert b''.join(bytes.fromhex(w)[::-1] for w in words) == (path/(p+'.rom')).read_bytes()
            assert (path/(p+'.trace')).stat().st_size == 24*int(r['instructions'])
    return manifest


def replay(batch, package, names):
    libs = package/'lib'
    lib = next(p for p in (libs/'libunicorn.2.dylib', libs/'libunicorn.so.2') if p.is_file())
    with tempfile.TemporaryDirectory(dir=batch) as tmp:
        exe = Path(tmp)/'crosscheck'
        subprocess.run([os.getenv('CC', 'cc'), '-O2', '-std=c11', '-Wall', '-Wextra', '-Werror',
                        '-I'+str(package/'include'), HERE/'crosscheck.c', lib,
                        '-Wl,-rpath,'+str(libs), '-o', exe], check=True)
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(('program', 'instructions', 'nonzero_rd', 'misa_adjusted',
                         'conditional', 'taken', 'jal_before_goal', 'jalr_before_goal'))
        for p in names:
            cmd = [exe] + [batch/(p+'.'+ext) for ext in ('rom', 'trace', 'regs')]
            result = subprocess.check_output(cmd, text=True).strip().split()
            writer.writerow([p]+result)
    return buf.getvalue().encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('batch', nargs='?', type=Path)
    ap.add_argument('--unicorn', type=Path, help='Python Unicorn 2.1.4 package root with lib and include')
    args = ap.parse_args()
    manifest = check(args.batch)
    evidence = HERE/'unicorn.csv'
    if args.unicorn:
        if not args.batch:
            ap.error('provide the generated batch for Unicorn')
        assert replay(args.batch, args.unicorn.resolve(), manifest) == evidence.read_bytes()
    rows = table(evidence)
    assert list(rows) == list(manifest)
    for p, r in rows.items():
        assert r['misa_adjusted'] == '1'
        for k in ('instructions', 'conditional', 'jal_before_goal', 'jalr_before_goal'):
            assert r[k] == manifest[p][k]
        assert 0 < int(r['taken']) < int(r['conditional'])
        assert 0 < int(r['nonzero_rd']) < int(r['instructions'])
    print('SoomRV input references verified for', len(rows), 'images,',
          sum(int(r['instructions']) for r in rows.values()), 'instructions and',
          sum(int(r['conditional']) for r in rows.values()), 'conditionals')


if __name__ == '__main__':
    main()
