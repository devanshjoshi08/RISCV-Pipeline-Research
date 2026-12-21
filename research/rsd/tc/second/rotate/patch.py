"""Permute nine PC bits only in the longest tag. Pass +rotate=0..8."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/TagePredictor.sv'
s=p.read_text()
before='reg[HASH_SIZE-1:0] predHashes[NUM_STAGES-2:0];'
assert s.count(before)==1
s=s.replace(before,"""`ifdef VERILATOR
integer tc_rotate;
initial begin
    if (!$value$plusargs("rotate=%d",tc_rotate)) $fatal("need rotation");
    if (tc_rotate<0 || tc_rotate>8) $fatal("outside range");
    $display("ROTATION %0d",tc_rotate);
end
`else
localparam integer tc_rotate=1;
`endif
function automatic logic [8:0] tagPC(input logic [8:0] pc);
    tagPC=(pc<<tc_rotate) | (pc>>(9-tc_rotate));
endfunction
"""+before)
for port in ['pred','write']:
    key=f'IN_{port}Addr[TAG_SIZE-1:0]'
    assert s.count(key)==1
    s=s.replace(key,f'i==4 ? tagPC({key}) : {key}')
p.write_text(s)
