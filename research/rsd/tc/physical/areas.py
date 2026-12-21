"""Disjoint cell area from LEF footprints and the pre/post OpenROAD JSON exports."""
from collections import Counter
from decimal import Decimal as Dec
from pathlib import Path
import csv
import json
import re
import sys

base=Path(sys.argv[1])
area={k:Dec(w)*Dec(h) for k,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',(base/'mod.lef').read_text(),re.S|re.M)}
rows=[]
for d in ('raw_serial','phase_split','phase12'):
    def load(stage):
        return json.loads((base/d/(stage+'.json')).read_text())['modules']['predictor']['cells']
    before=load('before')
    after=load('after')
    before={k.replace('.', '/', 1):v for k,v in before.items()}
    assert set(before)<=set(after)
    frontend={k:v for k,v in before.items() if k.startswith('frontend/')}
    # All state here belongs to the checkpoint slice. Walk back through the
    # combinational logic to form its complete fanin within this module.
    drivers={}
    inputs={}
    for k,v in frontend.items():
        inputs[k]=[]
        for p,(bit,) in v['connections'].items():
            if v['port_directions'][p]=='output':
                assert bit not in drivers
                drivers[bit]=k
            else:
                inputs[k].append(bit)
    ff={k for k,v in frontend.items() if v['type'].startswith('DFF_')}
    assert len(ff)==630
    checkpoint=ff.copy()
    work=list(ff)
    while work:
        for bit in inputs[work.pop()]:
            src=drivers.get(bit)
            if src and src not in checkpoint:
                checkpoint.add(src)
                work.append(src)
    def group(k):
        if k in ff: return 'checkpoint_flops'
        if k in checkpoint: return 'checkpoint_logic'
        if k in frontend: return 'pc_and_lane_controls'
        if k.startswith('lookup/'): return 'table'
        if k.startswith('controller/'): return 'controller'
        if k.startswith('clk'): return 'clock_tree'
        if k.startswith('tie_'): return 'ties'
        if after[k]['type'].startswith(('BUF_', 'CLKBUF_')): return 'inserted_buffers'
        raise ValueError(k)
    us={}
    for name,v in [('mapped',before),('global',after)]:
        sums,count=Counter(),Counter()
        for k,cell in v.items():
            label=group(k)
            sums[label]+=area[cell['type']]
            count[label]+=1
        us[name]=(sums,count)
        log=base/d/('place.log' if name=='mapped' else 'corners.log')
        reported=Dec(re.search(r'^  Total\s+\d+\s+([\d.]+)$',log.read_text(),re.M)[1])
        assert abs(sum(sums.values())-reported)<Dec('0.02')
    for label in sorted(us['global'][0]):
        row={'design':d,'component':label}
        for kind,(costs,counts) in us.items():
            row[kind+'_cells']=counts[label]
            row[kind+'_um2']=f'{costs[label]:.3f}'
        rows.append(row)
with open('areas.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
