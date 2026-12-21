from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',here.parent/'window/matched.py',root],check=True)
p=root/'src/BranchPredictor.sv'
s=p.read_text()
a='// Branch Target Updates'
assert s.count(a)==1
p.write_text(s.replace(a,"""always @(posedge clk) if (!rst && bpUpdateActive.valid) begin
    if (tc_train) assert (updHistory==bpFileRData.history);
    $display("Q %x %x %x %x %x",IN_pcFileRData.pc,updHistory,bpFileRData.tageID,
         {bpUpdateActive.fetchOffs,tc_train,tc_previous,bpFileRData.altPred,bpFileRData.predTaken,bpUpdateActive.branchTaken},
         {tagePredictor.writeHashes[2],tagePredictor.writeTags[2],
          tagePredictor.writeHashes[1],tagePredictor.writeTags[1],
          tagePredictor.writeHashes[0],tagePredictor.writeTags[0]});
end
"""+a))
