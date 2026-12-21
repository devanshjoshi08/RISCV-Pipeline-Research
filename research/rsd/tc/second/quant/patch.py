"""Modify the projected 32-bit readout only. Upstream raw updates selected by +tc_local."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/TagePredictor.sv'
s=p.read_text()
before='// Derive the exact W=32'
assert s.count(before)==1
s=s.replace(before,"""logic tc_quant;
initial begin
    if (!$test$plusargs("tc_local")) $fatal("need local mode");
    tc_quant=$test$plusargs("quantized");
    $display("QUANT %0d",tc_quant);
end
"""+before)
old='    else if (match24) tc_project32[31] = ~h[7];'
assert s.count(old)==1
s=s.replace(old,"""    if (tc_quant) begin
        tc_project32=h[31:0];
""" + ''.join(f"        tc_project32[{24+i}] = h[{24+i}] ^ (h[{32+4*i}:12]==h[{20+4*i}:0]);\n" for i in range(8)) + "    end")
p.write_text(s)
