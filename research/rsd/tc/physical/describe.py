"""Make a buffered wrapper for the legacy estimate and register groups for OpenSTA."""
from collections import defaultdict
from pathlib import Path
import re

inputs = dict(rst=1,reset_index=9,fetch_pc=32,service=1,update_pc=32,update_h=30,taken=1,
              btb_hit=2,is_cond=2,update_en=2,valid=2,miss=2,repair_cond=2,exec_taken=2,saved_h=60)
with Path('audit.v').open('w') as f:
    def put(s): print(s, file=f)
    put('module predictor(clk,'+','.join(inputs)+',history_q,direction_q);')
    put('input clk; output [29:0] history_q; output [1:0] direction_q;')
    put('wire [1:0] directions; wire [29:0] fetch_h;')
    for name, width in inputs.items():
        span = f'[{width-1}:0]' if width > 1 else ''
        put(f'input {span} {name}; wire {span} u_{name};')
        for i in range(width):
            pin = name + (f'[{i}]' if width > 1 else '')
            put(f'BUF_X1 driver_{name}_{i}(.A({pin}),.Z(u_{pin}));')
    for mod, label, pins in (
        ('CompactDirection', 'lookup', 'clk rst reset_index fetch_pc fetch_h directions service update_pc update_h taken'),
        ('shell', 'controller', 'clk rst directions btb_hit is_cond update_en valid miss repair_cond exec_taken saved_h fetch_h history_q direction_q')):
        put(f'{mod} {label}(' + ','.join(f'.{n}({"u_" if n in inputs else ""}{n})' for n in pins.split())+');')
    put('endmodule')

for name in ('raw_serial', 'phase_split', 'phase12'):
    directory = Path(name)
    directory.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for instance, filename in [('controller',name),('frontend','glue')]:
        text = Path(filename+'.v').read_text()
        for cell,q in re.findall(r'DFF_X1 (\w+) \([^;]*?\.Q\(([^)]+)\)',text):
            key=q.lstrip(chr(92)).split('[')[0]
            groups[key].append(instance+'/'+cell)
    assert {k:len(v) for k,v in groups.items()} == dict(direction_q=2,history_q=30,packet=60,stall_h=30,iq=480,result=60)
    with (directory/'groups.tcl').open('w') as f:
        for key,names in groups.items():
            if key not in ('direction_q','history_q'):
                print('if {!$legacy} {',file=f)
            print(f'set {key} [get_cells {{'+' '.join(names)+'}]',file=f)
            print('if {[llength $'+key+'] != '+str(len(names))+'} {error "missing '+key+'"}',file=f)
            if key not in ('direction_q','history_q'):
                print('}',file=f)
