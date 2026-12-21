from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
s=Path(sys.argv[1])/'src'
subprocess.run([sys.executable,'-B',here.parent.parent/'second/quant/with_loop.py',s.parent],check=True)
def change(name,before,after):
    p=s/(name+'.sv')
    content=p.read_text()
    assert content.count(before)==1,before
    p.write_text(content.replace(before,after))
change('TagePredictor','i < NUM_STAGES; i=i+1) begin\n\n        TageTable','i < NUM_STAGES; i=i+1) begin: instrument\n\n        TageTable')
change('TagePredictor','if (!$test$plusargs("tc_local")) $fatal("need local mode");','if ($test$plusargs("quantized")) $fatal("only literal or raw");')
change('BranchPredictor','// Branch Target Updates',(here/'observer.svh').read_text()+'\n// Branch Target Updates')
change('BranchPredictionTable','endmodule',"""longint unsigned consecutive,writes;
always @(posedge clk) if (!rst && resetIdx[IDX_LEN] && write_c.valid) begin
    writes<=writes+1;
    if (write_r.valid && write_c.addr==write_r.addr) consecutive<=consecutive+1;
end
endmodule""")
