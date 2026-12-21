"""Recount SoomRV RTL jobs from their logs, independently of configuration tables."""
import csv
from pathlib import Path
import re, lzma
import sys
import tarfile

here = Path(__file__).resolve().parent
w = csv.writer(sys.stdout, lineterminator='\n')
w.writerow(['archive', 'jobs', 'retirements', 'conditional', 'cycles'])
totals = [0]*4
for path in sorted(here.glob('*/*.tar.xz')):
    if path.parent.name == 'memory':  # separately checked RSD experiment
        continue
    counts = [0]*4
    names = set()
    with tarfile.open(path, 'r:xz') as t:
        for member in t:
            assert member.isfile() and member.name.endswith('.log') and member.name not in names
            names.add(member.name)
            log = t.extractfile(member).read()
            def fields(prefix):
                line, = re.findall(b'^'+prefix+b' (.*)$', log, re.M)
                return {k:int(v) for k,v in re.findall(rb'(\w+)=(\d+)', line)}
            check = fields(b'TC_CHECK')
            obs = fields(b'OBS')
            assert check[b'done']==1 and obs[b'count']==obs[b'retired']>0
            assert all(check[k]==obs[k] for k in (b'retired', b'cond', b'errors'))
            assert 0 <= obs[b'errors'] <= obs[b'cond'] <= obs[b'retired']
            assert obs[b'cycles'] >= obs[b'first'] > 0
            assert b'%Error' not in log and b'%Fatal' not in log
            for i,n in enumerate((1,obs[b'retired'],obs[b'cond'],obs[b'cycles'])):
                counts[i] += n
                totals[i] += n
    w.writerow([path.relative_to(here), *counts])
counts=[0]*4
for path in sorted((here/'census'/'streams').glob('*.xz')):
    log=lzma.decompress(path.read_bytes())
    line,=re.findall(b'^OBS (.*)$',log,re.M)
    obs={k:int(v) for k,v in re.findall(rb'(\w+)=(\d+)',line)}
    assert log.count(b' done=1\n')==1 and obs[b'count']==obs[b'retired']
    for i,n in enumerate((1,obs[b'retired'],obs[b'cond'],obs[b'cycles'])):
        counts[i]+=n
        totals[i]+=n
assert counts[0]==62
w.writerow(['census/streams',*counts])
w.writerow(['including_replays', *totals])
