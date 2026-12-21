"""Control that skips a provider's counter and usefulness update if its current tag differs."""
from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',here.parent.parent/'second/quant/with_loop.py',root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text().replace('if (!$test$plusargs("tc_local")) $fatal("need local mode");','if ($test$plusargs("quantized")) $fatal("raw or literal only");')
assert s!=p.read_text()
p.write_text(s)
p=root/'src/TageTable.sv'
s=p.read_text()
for old,new in [('IN_writeUpdate ||', '(IN_writeUpdate && tag[IN_writeAddr] == IN_writeTag) ||'),
                ('if (IN_writeUseful)', 'if (IN_writeUseful && tag[IN_writeAddr] == IN_writeTag)')]:
    assert s.count(old)==1
    s=s.replace(old,new)
assert s.count('endmodule')==1
s=s.replace('endmodule',"""longint unsigned skips;
always @(posedge clk) if (!rst && resetIdx[$clog2(SIZE)] && IN_writeValid && IN_writeUpdate &&
    (tag[IN_writeAddr]!=IN_writeTag)) skips<=skips+1;
final $display("GUARD %0d",skips);
endmodule""")
p.write_text(s)
