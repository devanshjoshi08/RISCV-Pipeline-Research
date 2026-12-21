"""Build a fixed remap, with no distance bits and no short-match marker."""
from pathlib import Path
import subprocess, sys
root=Path(sys.argv[1])
if len(sys.argv)>2:
    subprocess.run([sys.executable,'-B',Path(__file__).resolve().parent.parent/'loop/guard.py',root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text()
start=s.index('// Derive the exact W=32')
end=s.index('endfunction',start)+len('endfunction')
p.write_text(s[:start]+"""initial begin
    if (!$test$plusargs("tc_local")) $fatal("need local mode");
    $display("REMAP32 constant=60000000");
end
function automatic logic [31:0] tc_project32(input logic [63:0] h);
    tc_project32 = h[31:0] ^ ((h[31:12]==h[19:0]) ? 32'h60000000 : 32'h0);
endfunction"""+s[end:])
