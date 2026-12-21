"""Explicit source buffers for the optional standalone OpenSTA pass."""
from pathlib import Path
names=['h','y','service','longest','provider_prediction','final_prediction']
with Path('harness.v').open('w') as f:
    print('module harness('+','.join(names)+',q); output [3:0] q;',file=f)
    for name in names:
        bus='[29:0]' if name=='h' else ''
        print(f'input {bus} {name}; wire {bus} b_{name};',file=f)
        for i in range(30 if bus else 1):
            pin=name+(f'[{i}]' if bus else '')
            print(f'BUF_X1 in_{name}_{i}(.A({pin}),.Z(b_{pin}));',file=f)
    print('mapped dut('+','.join('.'+name+'(b_'+name+')' for name in names)+',.q(q)); endmodule',file=f)
