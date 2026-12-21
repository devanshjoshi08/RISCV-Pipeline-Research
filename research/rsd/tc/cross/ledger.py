"""Count each archived SoomRV job once. Includes replays, excludes older controls."""
from pathlib import Path
from collections import Counter
import csv,re,sys,tarfile
from probe.pack import decode
root=Path(__file__).resolve().parent
output=csv.writer(sys.stdout,lineterminator='\n')
output.writerow(['archive','jobs','retirements','conditional','cycles'])
total=Counter()
def observe(log):
    def read(k):
        body,=re.findall(b'^'+k+b' (.*)$',log,re.M)
        return {a:int(b) for a,b in re.findall(rb'(\w+)=(\d+)',body)}
    check,o=read(b'TC_CHECK'),read(b'OBS')
    assert check[b'done']==1 and o[b'count']==o[b'retired']>0
    assert all(check[k]==o[k] for k in (b'retired',b'cond',b'errors'))
    assert 0<=o[b'errors']<=o[b'cond']<=o[b'retired']
    assert o[b'cycles']>=o[b'first']>0
    assert b'%Error' not in log and b'%Fatal' not in log
    return (1,o[b'retired'],o[b'cond'],o[b'cycles'])
def emit(label,counts):
    assert counts[0]>0
    output.writerow([label,*[counts[i] for i in range(4)]])
    total.update(counts)
for path in sorted(root.glob('*/*.tar.xz')):
    counts=Counter()
    with tarfile.open(path,'r|xz') as tar:
        names=set()
        for f in tar:
            assert f.isfile() and f.name.endswith('.log') and f.name not in names
            names.add(f.name)
            counts.update(dict(enumerate(observe(tar.extractfile(f).read()))))
    emit(path.relative_to(root),counts)
counts=Counter()
for path in sorted((root/'probe/logs').glob('*.xz')):
    counts.update(dict(enumerate(observe(decode(path.read_bytes())))))
assert counts[0]==124
emit('probe/logs',counts)
assert total[0]==124+124+61+4+246+60+12+276,total[0]
output.writerow(['including_replays',*[total[i] for i in range(4)]])
