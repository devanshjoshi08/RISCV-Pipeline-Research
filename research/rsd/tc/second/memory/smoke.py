"""Pre-grid integrity gate. Confirm the marker, no-conflict case and all paired controls."""
from pathlib import Path
import csv
import re
import sys

HERE = Path(__file__).resolve().parent
TC = HERE.parents[1]
GRID = ['ct30','ct38','cl30','cl38']
POLICIES = ['native', 'rotate', 'confirm']
PROBES = ['depthconv','gsm_dec']

def read(path):
    with path.open() as source:
        return list(csv.DictReader(source))

def job(row):
    return row['program']+'_'+row['model']+row['mode']

def probes():
    for policy in POLICIES:
        for program in PROBES:
            yield policy+'_'+program, policy, [program+'_'+arm for arm in GRID]

def main(work):
    assert __debug__
    ordinary = read(TC/'run/dev.csv') + read(TC/'run/extra_dev.csv')
    ordinary += [r for r in read(TC/'admission/transfer.csv') if r['policy']=='ordinary']
    rotating = read(TC.parents[0]/'e29/clearDev.csv') + read(TC/'admission/memory/rotate.csv')
    for folder, policy, jobs in probes():
        rows=read(work/folder/'summary.csv')
        assert list(map(job,rows)) == jobs
        for row in rows:
            name=job(row)
            log=(work/folder/name/'sim.log').read_text()
            assert re.findall(r'^CONFIRM (\d+)$',log,re.M)==[str(int(policy=='confirm'))]
            assert int(row['sweep'])==int(policy=='rotate')
            if row['program']=='depthconv':
                assert re.findall(r'^REQUESTS (\d+)$',log,re.M)==['0']
            if policy!='confirm' or row['program']=='depthconv':
                controls = rotating if policy=='rotate' else ordinary
                ref, = [r for r in controls if job(r)==name]
                assert row=={k:ref[k] for k in row},(folder,name)
        print(folder,len(jobs),'passed')

if __name__=='__main__': main(Path(sys.argv[1]))
