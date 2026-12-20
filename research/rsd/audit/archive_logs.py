"""Keep unedited run output and input digests. Omit tool builds and third-party executables."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tarfile

parser = argparse.ArgumentParser(description=__doc__)
for name in ('output','pilot','prior','e12','extensions'):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
later = args.extensions
locations = [
    ('R0', args.pilot, 60), ('replay', args.prior, 629),
    ('e12/data', args.e12/'data', 130), ('e12/held', args.e12/'held', 36),
    ('e13/old', later/'old', 180), ('e13/extra', later/'extra', 216),
    ('e13/sort', later/'sort', 36), ('e14', later/'e14', 55), ('e15', later/'e15', 6),
    ('e16', later/('layouts' if (later/'layouts').is_dir() else 'relocated'), 165),
    ('e17', later/'e17', 572),
]

def items():
    for name, root, count in locations:
        logs = sorted(root.rglob('sim.log'))
        if len(logs) != count:
            raise ValueError((root, count, len(logs)))
        for log in logs:
            loc = Path(name)/log.parent.relative_to(root)
            digest = sha256((log.parent/'code.hex').read_bytes()).hexdigest()
            yield str(loc/'code.sha256'), (digest+'  code.hex\n').encode()
            for file in ('sim.log', 'reg.out.hex', 'serial.out.txt'):
                yield str(loc/file), (log.parent/file).read_bytes()

with tarfile.open(args.output,'x:xz',preset=1) as tf:
    for name, blob in items():
        info = tarfile.TarInfo(name)
        info.size = len(blob)
        tf.addfile(info,BytesIO(blob))
with tarfile.open(args.output,'r|xz') as tf:
    for entry, (name, blob) in zip(tf,items(),strict=True):
        if entry.name != name or tf.extractfile(entry).read() != blob:
            raise ValueError(name)
for name, _, count in locations:
    print(name, count)
print(sum(n for _,_,n in locations), 'raw run records matched after compression')
