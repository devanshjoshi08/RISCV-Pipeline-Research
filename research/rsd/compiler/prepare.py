"""Build and check the E23 alternate-optimization images with frozen repetition counts."""
import argparse
import csv
import importlib.util
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('frozen_images', HERE.parent/'unseen/prepare.py')
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)


def build(proc, work):
    assert prev.base.FLAGS.count('-O2') == 1
    prev.base.FLAGS[prev.base.FLAGS.index('-O2')] = '-Os'
    print(subprocess.check_output(['riscv64-elf-gcc','--version'],text=True).splitlines()[0])
    print(' '.join(prev.base.FLAGS))
    batch = prev.NewBatch(proc,work)
    assert not (batch.work/'attempts.csv').exists()
    with (HERE.parent/'unseen/manifest.csv').open() as f:
        original = list(csv.DictReader(f))
    assert [r['program'] for r in original] == list(prev.PROGRAMS)
    batch.setup()
    successes=[]
    attempts=[]
    for r in original:
        name = r['program']
        reps = int(r['repetitions'])
        symbol = prev.PROGRAMS[name][1]
        record = dict(program=name, repetitions=reps, status='FAIL', error='')
        try:
            ref, manifest, branches = batch.checked(name,reps,symbol)
            assert ref['program'] == branches['program'] == manifest['program'] == name
            assert ref['instructions'] == branches['instructions'] == manifest['instructions']
            assert branches['sha256'] == manifest['hex_sha256']
            record.update(status='PASS')
            successes.append((ref,manifest,branches))
            print(name,reps,manifest['instructions'],manifest['branch_sites'],branches['sha256'],flush=True)
        except Exception as exc:
            traceback.print_exc()
            record.update(error=repr(exc))
        attempts.append(record)
        prev.base.write_csv(batch.work/'attempts.csv',attempts)
    if successes:
        for fn,rows in zip(['reference.csv','manifest.csv','branches.csv'],zip(*successes),strict=True):
            prev.base.write_csv(batch.work/fn,rows)
    if len(successes)!=len(original):
        raise RuntimeError('Incomplete alternate image set, see attempts.csv')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('processor',type=Path)
    ap.add_argument('work',type=Path)
    args=ap.parse_args()
    build(args.processor,args.work)
