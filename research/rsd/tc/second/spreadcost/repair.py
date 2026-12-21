"""Repair the unique capacitance violation by one drive-strength increment."""
from decimal import Decimal
from pathlib import Path
import json
import re
import subprocess as sp
import sys
from flow import build,report,JOBS
from timing import Library


def repair():
    graph=json.loads(Path('complete.json').read_text())
    net=graph['modules'].pop('mapped_complete')
    graph['modules']['mapped_resized']=net
    lib=Library(Path('cells.lib'))
    # Sum every input pin's nominal capacitance and the unchanged external loads.
    load={}
    sinks={}
    drivers={}
    for port in net['ports'].values():
        if port['direction']=='output':
            for i in port['bits']: load[i]=load.get(i,0)+4
    for cell in net['cells'].values():
        caps,limit,_=lib.cell(cell['type'])
        for pin,(bit,) in cell['connections'].items():
            if pin in caps:
                load[bit]=load.get(bit,0)+caps[pin]
                sinks[bit]=sinks.get(bit,0)+1
            else:
                assert bit not in drivers
                drivers[bit]=(limit,cell)
    bit,=[b for b,(limit,_) in drivers.items() if load[b]>limit]
    limit,cell=drivers[bit]
    assert cell['type']=='NOR4_X1'
    assert lib.cell('NOR4_X2')[0].keys()==lib.cell(cell['type'])[0].keys()
    newlimit=lib.cell('NOR4_X2')[1]
    assert load[bit]<newlimit
    build.write_csv('repair.csv',[dict(design='complete',json_net=bit,sinks=sinks[bit],
                    driver=cell['type'],load_fF=f'{load[bit]:.6f}',max_fF=limit,
                    new_driver='NOR4_X2',new_max_fF=newlimit)])
    cell['type']='NOR4_X2'
    # Recompute all upstream loads and all arrival/slew values on this netlist.
    Path('resized.json').write_text(json.dumps(graph))
    log=build.run_ys('repair',['read_json resized.json','check -assert',
                              'stat -liberty cells.lib','write_verilog -noattr resized.v'])
    areas={n:Decimal(w)*Decimal(h) for n,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([.\d]+) BY ([.\d]+) ;',Path('cells.lef').read_text(),re.M|re.S)}
    area=sum(areas[c['type']] for c in net['cells'].values())
    assert area==Decimal(re.search(r'Chip area for module.*?:\s*([.\d]+)',log)[1])
    cost=report.data('cost.csv')
    assert cost[-1]['design']=='complete' and len(net['cells'])==int(cost[-1]['gates'])
    assert area-Decimal(cost[-1]['area_um2'])==areas['NOR4_X2']-areas['NOR4_X1']
    cost.append(dict(design='resized',gates=len(net['cells']),area_um2=f'{area:.3f}',
                     delay_ps='',start='',end=''))
    build.write_csv('cost.csv',cost)
    code=Path('timing_jobs.py').read_text()
    assert code.count(repr(JOBS))==1
    Path('timing_repair.py').write_text(code.replace(repr(JOBS),repr(JOBS+['resized'])))
    sp.run([sys.executable,'-B','timing_repair.py'],check=True)
    assert all(x['design_extrapolated']==x['design_overloaded']==('1' if x['design']=='complete' else '0')
               for x in report.data('paths.csv'))
    print(Path('repair.csv').read_text())
    print(Path('cost.csv').read_text())


if __name__=='__main__':
    repair()
