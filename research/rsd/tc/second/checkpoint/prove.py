"""Check every mapped register transition from arbitrary current binary state."""
from pathlib import Path
from measure import JOBS, yosys
import json


def cut(module, width, name):
    net = json.loads(Path(name+'.json').read_text())['modules']['mapped_'+name]
    fanin, flops = set(), {}
    for k,cell in list(net['cells'].items()):
        con = cell['connections']
        for pin,bits in con.items():
            if cell['port_directions'][pin]=='input':
                bit, = bits
                fanin.add(bit)
        if cell['type']=='DFF_X1':
            assert con['CK']==net['ports']['clk']['bits']
            assert set(con)=={'CK','D','Q','QN'}
            q, = con['Q']
            assert q not in flops
            flops[q] = (con['D'][0],con['QN'][0])
            del net['cells'][k]
        else:
            assert 'FF' not in cell['type'] and 'LAT' not in cell['type']
    assert not ({b for a,b in flops.values()} & fanin)
    ordering = []
    if module=='RegFile':
        for i in range(32):
            row = net['netnames'][f'mem[{i}]']['bits']
            assert len(row)==width
            ordering.extend(row)
        ordering.extend(net['ports']['OUT_rdata']['bits'])
        assert net['ports']['IN_re']['bits'][0] not in fanin
    else:
        ordering.extend(net['ports']['history']['bits'])
    assert set(ordering)==set(flops) and len(ordering)==len(flops)
    n = len(ordering)
    net['ports']['state_now']=dict(direction='input',bits=ordering)
    net['ports']['state_next']=dict(direction='output',bits=[flops[b][0] for b in ordering])
    net['attributes']={}
    Path(name+'_cut.json').write_text(json.dumps({'modules':{'cut': net}}))
    if module=='RegFile':
        port = f'input IN_re, IN_we, input [4:0] IN_raddr, IN_waddr, input [{width-1}:0] IN_wdata'
        # The mapped read output is unconstrained architecturally when IN_re is low.
        # The miter checks a stronger property, unconditional old-row capture.
        rule = ('\n'.join(
            f"assign expected[{(i+1)*width-1}:{i*width}] = "
            f"(IN_we && IN_waddr==5'd{i}) ? IN_wdata : state_now[{(i+1)*width-1}:{i*width}];"
            for i in range(32))+
            f'\nassign expected[{n-1}:{n-width}] = state_now[IN_raddr * {width} +: {width}];')
    else:
        port = f'input rst, pc_valid, recovery, input [{width-1}:0] updated'
        rule = "assign expected = rst ? 0 : (pc_valid || recovery) ? updated : state_now;"
    inputs = [p for p,v in net['ports'].items() if v['direction']=='input']
    args = ', '.join(f'.{p}({p})' for p in inputs+['state_next'])
    Path(name+'_check.sv').write_text(f'''module check(input clk, {port}, input [{n-1}:0] state_now, output bad);
wire [{n-1}:0] state_next, expected;
cut dut({args});
{rule}
assign bad = (state_next!=expected);
endmodule
''')
    return f'''log ==== {name} ====
read_verilog cells.v
read_json {name}_cut.json
read_verilog -sv {name}_check.sv
prep -top check -flatten
opt -full
check -assert
sat -verify -prove bad 0
design -reset
'''


if __name__=='__main__':
    Path('proof.ys').write_text(''.join(cut(*args) for args in JOBS))
    yosys('proof.ys','proof.log')
    assert Path('proof.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==len(JOBS)
