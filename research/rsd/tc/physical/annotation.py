"""Check every OpenSTA unannotated driver against separately exported post-ECO connectivity."""
from collections import Counter
from pathlib import Path
import json
import re
import sys

base=Path(sys.argv[1])
for d in ('raw_serial','phase_split','phase12'):
    net=json.loads((base/d/'after.json').read_text())['modules']['predictor']
    loads=Counter()
    drivers={}
    for name,p in net['ports'].items():
        for i,b in enumerate(p['bits']):
            label=name+(f'[{i}]' if len(p['bits'])>1 else '')
            if p['direction']=='input': drivers[label]=b
            else: loads[b]+=1
    for inst,cell in net['cells'].items():
        for pin,con in cell['connections'].items():
            if not con: continue
            b,=con
            if cell['port_directions'][pin]=='output': drivers[inst+'/'+pin]=b
            else: loads[b]+=1
    report=(base/d/'corners.log').read_text()
    n,body=re.search(r'Found (\d+) unannotated drivers.\n(.*?)Found 0 partially',report,re.S).groups()
    inactive=set(body.split())
    empty={k for k,b in drivers.items() if loads[b]==0}
    dummies={k for k in inactive if k.split('/')[0].startswith('clkload')}
    assert all(set(net['cells'][k.split('/')[0]]['connections'])=={'A'} for k in dummies)
    assert inactive==empty|dummies, (len(inactive),len(empty),list(inactive-empty-dummies)[:7],list(empty-inactive)[:7])
    assert len(inactive)==int(n)
    pins=[p for p in drivers if loads[drivers[p]]]
    assert (base/d/'fixed_default.spef').read_text().count('*D_NET ')==len(pins)
    print(d,len(inactive),'driver pins unannotated, all unused,',len(pins),'loaded nets, all annotated')
