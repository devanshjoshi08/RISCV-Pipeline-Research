"""Apply one common BUF_X2 substitution rule to overloaded table buffers."""
from collections import defaultdict
import json
import os
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from run import run
from timing import Library
from whole import Sequential,load_design


def main(work):
    os.chdir(work)
    lib=Library(Path('cells.lib'))
    seq=Sequential(lib)
    net=load_design('table','CompactDirection')
    loads=defaultdict(float)
    for cell in net['cells'].values():
        name,pins=cell['type'],cell['connections']
        if name=='DFF_X1':
            loads[pins['D'][0]]+=seq.dcap
        else:
            for pin,cap in lib.cell(name)[0].items():
                loads[pins[pin][0]]+=cap
    selected=[]
    with open('resize.csv','w') as log:
        print('cell,net,load_fF,before_max_fF,after_max_fF',file=log)
        for key,cell in net['cells'].items():
            if cell['type']!='BUF_X1':
                continue
            bit=cell['connections']['Z'][0]
            limit=lib.cell('BUF_X1')[1]
            if loads[bit]>limit:
                assert loads[bit] < lib.cell('BUF_X2')[1]
                assert bit not in net['ports']['directions']['bits']
                selected.append(key)
                print(key,bit,round(loads[bit],6),limit,lib.cell('BUF_X2')[1],sep=',',file=log)
    assert len(selected)==3
    Path('resize.ys').write_text(f"""read_json table.json
select -set resize {' '.join('CompactDirection/c:'+name for name in selected)}
select -assert-count {len(selected)} @resize
chtype -set BUF_X2 @resize
stat -liberty cells.lib
write_json table_fixed.json
write_verilog -noattr table_fixed.v
""")
    run(os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s','resize.ys',log='table_fixed.log')
    changed=load_design('table_fixed','CompactDirection')
    assert net['ports']==changed['ports'] and net['cells'].keys()==changed['cells'].keys()
    for key,c in net['cells'].items():
        other=changed['cells'][key]
        assert other['connections']==c['connections']
        assert other['type']==('BUF_X2' if key in selected else c['type'])
    run('iverilog','-g2012','-s','gate_check','-o','fixed_check','gate_check.sv','table_fixed.v','cells.v',
        log='fixed.compile')
    run('vvp','fixed_check',log='fixed.log')
    assert 'PASS 2048 cycles and 4096 mapped predictions' in Path('fixed.log').read_text()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]).resolve())
