"""Small offline checks of the audit summaries. See audit.py for full replay."""
from collections import Counter
import csv, json, lzma, hashlib, sys
from pathlib import Path
assert __debug__
d = Path(__file__).resolve().parent
r = d.parents[1]
stock = json.loads(lzma.decompress((r/'tc/cbp/logs.json.xz').read_bytes()))
stats = Counter()
windows = 0
for row in csv.DictReader((r/'horizon/teacher/inputs.csv').open()):
    name = row['window']+'_'+row['category']
    s = (d/'reports'/(name+'.txt')).read_text().splitlines()
    assert s[0].startswith(name+' ') and s[-1]=='All checks passed'
    log = stock[name+'_-1']
    assert s[5]=='sim.log '+hashlib.sha256(log.encode()).hexdigest()
    epochs = [[int(v.split()[k]) for k in (0,1,2,4,5,10)]
              for v in log.split('EPOCH       Instr')[1].splitlines()[1:8]]
    assert epochs==[list(map(int,v.split()[1:])) for v in s if v.startswith(('epoch ','tail '))]
    t = Counter({x[0]:int(x[1]) for x in (v.split() for v in s) if len(x)==2 and x[1].isdecimal()})
    p = list(map(int,next(v for v in s if v.startswith('path column sums')).split()[6:]))
    assert len(p)==15 and p[3]==t['candidate_nodes']==t['greedy_extensions']
    assert t['terminal_candidate_nodes']<=p[2]<=t['all_load_nodes']==t['single_tests']
    assert max(p[5:7])<=p[9]<=p[12]<=p[13]<=p[0]
    assert p[5]<=p[7]<=p[13] and p[10]<=p[8]<=p[13]
    assert t['events_rows']==sum(z[4] for z in epochs[1:])
    assert t['loads_rows']==t['path_rows']<=t['events_rows']
    assert t['zeroA_other_source']==0
    for k in ['alu','ldst']:
        line = next(v for v in s if v.startswith(k+' peak ')).split()
        assert int(line[-1])==t[k+'_excess']
        t[k+'_over_cycles'] = int(line[4])
    t['pieces'] = int(next(v for v in s if v.startswith('pieces')).split()[1])
    t['conditionals'] = sum(z[3] for z in epochs)
    t['terminals'] = p[2]
    t['age'] = p[0]
    t['single'] = p[9]
    t['greedy'] = p[12]
    t['all_loads'] = p[13]
    stats.update(t)
    windows += 1
assert windows==12
out = ''.join(f'{k} {stats[k]}\n' for k in sorted(stats))
if sys.argv[1:]==['--write']:
    (d/'report.txt').write_text(out)
assert (d/'report.txt').read_text()==out
print(out,end='')
