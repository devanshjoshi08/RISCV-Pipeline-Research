"""Only change two tag outputs, preserving the row of literal."""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1])
q=Path(__file__).resolve().parent.parent/'quant'
subprocess.run([sys.executable,'-B',q/'with_loop.py',root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text()
before='\n    end\nend\n\nreg[7:0] random;'
assert s.count(before)==1
s=s.replace(before,"""
        if (i==3) begin
            predTags[i][0] ^= IN_predHistory[0] & (IN_predHistory[31:12]==IN_predHistory[19:0]);
            writeTags[i][0] ^= IN_writeHistory[0] & (IN_writeHistory[31:12]==IN_writeHistory[19:0]);
            predTags[i][1] ^= IN_predHistory[26] ^ tc_pred_view[3][26];
            writeTags[i][1] ^= IN_writeHistory[26] ^ tc_write_view[3][26];
        end"""+before)
s=s.replace('$display("QUANT %0d",tc_quant);','if (tc_quant) $fatal("incompatible"); $display("TAGPAIR");')
assert 'TAGPAIR' in s
p.write_text(s)
