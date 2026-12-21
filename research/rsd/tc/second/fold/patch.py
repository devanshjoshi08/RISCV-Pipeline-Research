"""Instrumentation build. Mode muxes are removed for static synthesis."""
import json,sys
from pathlib import Path
f=Path(sys.argv[1])/'src/TagePredictor.sv'
s=f.read_text()
coef=json.loads(Path(__file__).with_name('columns.json').read_text())
before='reg[HASH_SIZE-1:0] predHashes[NUM_STAGES-2:0];'
assert s.count(before)==1
declarations="""
integer tc_mode;
initial begin
    if (!$value$plusargs("tc_mode=%d",tc_mode)) $fatal("expected mode");
    $display("FOLD %0d",tc_mode);
end
always @(posedge clk) begin
    if (tc_mode==0 && !rst && IN_writeValid)
        $display("EVENT %x %x %0d %0d", IN_writeAddr, IN_writeHistory, IN_writeTaken, IN_writePred);
end
function automatic logic [63:0] tc_view(input logic [63:0] h, input integer mode);
    case (mode)
"""
for i,name in enumerate(['stride','code','shuffled'],1):
    terms=[' ^ '.join(f'h[{24+j}]' for j,d in enumerate(coef[name]) if d>>k&1) for k in range(7,-1,-1)]
    declarations+=f"        {i}: tc_view = {{h[63:32], "+', '.join(terms)+", h[23:0]};\n"
declarations+="""
        default: tc_view=h;
    endcase
endfunction
"""
for op,var in [('IN_predHistory','tc_pred_view'),('IN_writeHistory','tc_write_view')]:
    assert s.count(op+'[')==3
    s=s.replace(op+'[',var+'[i][')
    declarations+=f"""
wire [63:0] {var}[NUM_STAGES-2:0];
for (genvar g=0; g<NUM_STAGES-1; g=g+1)
    assign {var}[g] = (g==3) ? tc_view({op},tc_mode) : {op};
"""
f.write_text(s.replace(before,declarations+before))
