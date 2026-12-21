from pathlib import Path
import sys
src=Path(sys.argv[1])/'src'
p=src/'TagePredictor.sv'
s=p.read_text()
s=s.replace('logic tc_short_enabled,tc_local;',"""logic tc_short_enabled,tc_local;
integer tc_subset;
initial begin
    if (!$value$plusargs("subset=%d",tc_subset)) $fatal("subset");
    $display("SUBSET %0d",tc_subset);
end
function automatic logic tc_gate(input logic [30:0] a);
    return a[30:3]==28'h188 ? tc_subset[0] :
           a[30:3]==28'h18d ? tc_subset[1] : tc_subset[2];
endfunction""")
for port in ['pred','write']:
    old='tc_'+port+'_view[tc_i] = tc_short_enabled ?'
    assert s.count(old)==1
    s=s.replace(old,old[:-1]+'&& tc_gate(IN_'+port+'Addr) ?')
p.write_text(s)
p=src/'BranchPredictor.sv'
s=p.read_text().replace('// Branch Target Updates',"""always @(posedge clk)
    if (!rst && bpUpdateActive.valid &&
        (IN_pcFileRData.pc[30:3]==28'h188 || IN_pcFileRData.pc[30:3]==28'h18d))
        $display("TRAIN %x %0d %0d %0d %0d %x %x %x %x",IN_pcFileRData.pc,
             bpUpdateActive.fetchOffs,bpFileRData.tageID,bpFileRData.predTaken,
             bpUpdateActive.branchTaken,updHistory,tagePredictor.tc_write_view[3][31:0],
             tagePredictor.writeHashes[3],tagePredictor.writeTags[3]);
// Branch Target Updates""")
p.write_text(s)
