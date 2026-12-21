from pathlib import Path
import subprocess,sys
h=Path(__file__).resolve().parent
subprocess.run([sys.executable,'-B',h.parent/'quant/with_loop.py',sys.argv[1]],check=True)
p=Path(sys.argv[1])/'src/TagePredictor.sv'
s=p.read_text()
anchor='reg[7:0] random;'
assert s.count(anchor)==1
p.write_text(s.replace(anchor,"""always @(posedge clk) if (!rst && IN_writeValid)
    $display("C %x %x %x %x %d",IN_writeAddr,IN_writeHistory,writeHashes[3],writeTags[3],IN_writeTaken);
"""+anchor))
