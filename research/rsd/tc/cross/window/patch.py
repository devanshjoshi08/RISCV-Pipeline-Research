from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1])
h=Path(__file__).resolve().parent
subprocess.run([sys.executable,'-B',h.parent.parent/'second/quant/with_loop.py',root],check=True)
p=root/'src/TagePredictor.sv'
s=p.read_text().replace('if (!$test$plusargs("tc_local")) $fatal("need local mode");','if ($test$plusargs("quantized")) $fatal("only literal or raw");')
assert s!=p.read_text()
decl='logic tc_quant;'
assert s.count(decl)==1
s=s.replace(decl,"""integer tc_window;
initial begin
    if (!$value$plusargs("window=%d",tc_window) || tc_window<0 || tc_window>2)
        $fatal("window mode");
    $display("WINDOW %0d",tc_window);
end
"""+decl)
anchor='\n    end\nend\n\nreg[7:0] random;'
assert s.count(anchor)==1
logic=''
for i,w in enumerate((4,8,16)):
    for port in ('pred','write'):
        h='IN_'+port+'History'
        logic+=f"""
        if (i=={i} && tc_window!=0) begin
            automatic logic both=(tc_window==1) ? ({h}[{w-1}:0]=={h}[{2*w-1}:{w}]) : {h}[{w}];
            {port}Tags[i][8] ^= both;
            {port}Hashes[i][7] ^= both;
        end"""
p.write_text(s.replace(anchor,logic+anchor))
