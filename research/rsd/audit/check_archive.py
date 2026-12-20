"""Check the saved logs without a compiler or simulator. No extraction to disk."""
from collections import Counter
import csv
from pathlib import Path
import re
import tarfile

if not __debug__:
    raise RuntimeError("Run without Python optimization")
root = Path(__file__).resolve().parents[1]
expected = {}

def add(folder, csv_path, job):
    with (root/csv_path).open() as inp:
        for row in csv.DictReader(inp):
            path = Path(folder)/job(row)
            assert path not in expected, path
            expected[path] = row

for folder, stem in [('data','summary'),('held','holdout')]:
    add('e12/'+folder, 'e12/'+stem+'.csv',
        lambda r: '{program}_{predictor}_{service}_{saved_provider}_'.format(**r)+str(int(r['memory']=='sweep')))
for group in ('old','extra','sort'):
    add('e13/'+group, 'e13/'+group+'/summary.csv', lambda r: '{program}_{predictor}_{memory}'.format(**r))
for pad in (0,4,64,256):
    add(f'e16/run{pad}' if pad else 'e14', f'e16/{pad}/summary.csv' if pad else 'e14/summary.csv',
        lambda r: '{program}_{predictor}'.format(**r))
    add(f'e17/{pad}', f'e17/{pad}/summary.csv', lambda r: '{program}_{predictor}_{jump}_{sweep}'.format(**r))
for h in (6,10):
    for mode in ('passive','correct','restore'):
        name = f'{h}_{mode}'
        trace = (root/'e15'/(name+'.txt')).read_text()
        expected[Path('e15')/name] = dict(
            cycles=re.search(r'^Elapsed cycles: +(\d+)$',trace,re.M)[1], instructions='5246265',
            sha256='0192901b44d34f1b6b7127f97070d758df2de82aed52b22ce7ce8990536dc069')
assert len(expected) == 1396
stats = Counter()
seen = set()
with tarfile.open(root/'logs/raw-runs.tar.xz','r|xz') as archive:
    it = iter(archive)
    for first in it:
        path = Path(first.name).parent
        assert path not in seen, path
        seen.add(path)
        stats[path.parts[0]] += 1
        def read(member, filename):
            assert member.isfile() and member.name == str(path/filename), member.name
            return archive.extractfile(member).read()
        digest = read(first,'code.sha256').split()[0].decode()
        log = read(next(it),'sim.log')
        regs = [int(s,16) for s in read(next(it),'reg.out.hex').split()]
        read(next(it),'serial.out.txt')
        assert len(regs) == 65 and regs[0] == 0 and regs[32] == 0x1004 and not any(regs[33:]), path
        assert log.count(b'Simulation result: pc_goal') == 1 and b'Assertion failed' not in log, path
        if path.parts[0] in ('R0','replay'):
            continue
        row = expected.pop(path)
        assert digest == row['sha256'], path
        for prefix, key in [(b'Elapsed cycles', 'cycles'),(b'Num of committed RISC-V-ops','instructions')]:
            assert re.findall(b'^'+prefix+rb': +(\d+)$',log[-8192:],re.M) == [row[key].encode()], path
assert not expected and stats['R0']==60 and stats['replay']==629
print(len(seen), 'unique simulator outputs, successful exits and register dump checks')
print('1396 E12 to E17 input digests, cycle totals and retired instruction totals agree with archived results.')
