"""Replay the same saved packets in four early-training, one-bank models."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from proof import HERE, COL, MODES

if not __debug__:
    raise RuntimeError('Enable assertions')
FIELDS = ('events base_errors packet_wrong projected_keys native_keys direct_misses replacements '
          'conflict_misses conflict_fallback_errors alias_hits different_2bit '
          'native_cold_errors projected_cold_errors '
          'direct_last unlimited_last exact_last direct_2bit unlimited_2bit exact_2bit').split()


def replay(exe, byname):
    hdr = (' '.join(str(col) for m in MODES for col in COL[m])+'\n').encode()
    digest = {}
    with tarfile.open(HERE.parent/'fold/fold.tar.xz','r|xz') as src:
        for item in src:
            if not item.name.endswith('_identity.log'):
                continue
            program = item.name.removesuffix('_identity.log')
            assert item.isfile() and (program,'identity') not in digest
            body = src.extractfile(item).read()
            assert body.startswith(b'FOLD 0\n')
            result = subprocess.check_output([exe],input=hdr+body[7:body.index(b'TC_CHECK ')])
            for i, line in enumerate(result.splitlines()):
                k, *values = map(int, line.split())
                assert k == i and len(values) == len(FIELDS)
                d = dict(zip(FIELDS,values))
                row = byname[program,MODES[k]]
                for field in ('events','packet_wrong','projected_keys','native_keys'):
                    assert d[field] == int(row[field]), (program,k,field)
                for field in ('whole_cycles','whole_errors'):
                    d[field] = int(row[field])
                digest[program,MODES[k]] = d
    assert digest.keys() == byname.keys()
    return digest


def main():
    with (HERE/'incidence.csv').open(newline='') as src:
        data = {(r['group'],r['mode']):r for r in csv.DictReader(src)
                if r['scope']=='all' and r['programs']=='1'}
    programs = [p for p,m in data if m=='identity']
    assert len(programs)==45
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/'churn'
        subprocess.run([os.getenv('CXX','c++'), '-std=c++17','-O2','-Wall','-Wextra','-Werror',
                        HERE/'churn.cpp','-o',exe],check=True)
        stats = replay(exe,data)
    groups = [('earlier26',programs[:26]), ('recent11',programs[26:37]), ('transfer8',programs[37:]),
              ('all45',programs), ('without_isqrt',[p for p in programs if p!='isqrt'])]
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['group','mode',*FIELDS,'capacity_2bit','capacity_last','whole_errors','whole_cycles'])
    for name, members in groups + [(p,[p]) for p in programs]:
        for mode in MODES:
            totals = Counter()
            for p in members:
                totals.update(stats[p,mode])
            writer.writerow([name,mode,*[totals[k] for k in FIELDS],
                             totals['direct_2bit']-totals['unlimited_2bit'],
                             totals['direct_last']-totals['unlimited_last'],
                             totals['whole_errors'],totals['whole_cycles']])


if __name__=='__main__':
    main()
