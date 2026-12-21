"""Change only the 32-bit bank view and optionally one final tag bit."""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1])
q=Path(__file__).resolve().parent.parent/'quant'
subprocess.run([sys.executable,'-B',q/('with_loop.py' if len(sys.argv)>2 else 'patch.py'),root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text()
a=s.index('logic tc_quant;')
b=s.index('// Derive the exact W=32',a)
s=s[:a]+"""logic tc_complete;
initial begin
    if (!$test$plusargs("tc_local")) $fatal("need local mode");
    tc_complete=$test$plusargs("complete");
    $display("SPREAD complete=%0d",tc_complete);
end
"""+s[b:]
a=s.index('    if (tc_quant) begin')
b=s.index('endfunction',a)
s=s[:a]+"""    tc_project32[31] = h[31] ^ (tc_project32[26] ^ h[26]);
    tc_project32[26] = h[26];
"""+s[b:]
before='\n    end\nend\n\nreg[7:0] random;'
assert s.count(before)==1
s=s.replace(before,"""
        if (i==3 && tc_complete) begin
            predTags[i][0] ^= IN_predHistory[0] & (IN_predHistory[31:12]==IN_predHistory[19:0]);
            writeTags[i][0] ^= IN_writeHistory[0] & (IN_writeHistory[31:12]==IN_writeHistory[19:0]);
        end"""+before)
p.write_text(s)
