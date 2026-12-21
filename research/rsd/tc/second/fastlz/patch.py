from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
subprocess.run([sys.executable,'-B',here.parent/'quant/with_loop.py',sys.argv[1]],check=True)
p=Path(sys.argv[1])/'src/TagePredictor.sv'
s=p.read_text()
assert s.count('logic tc_quant;')==1
s=s.replace('logic tc_quant;',"""logic tc_quant;
integer tc_scope;
initial begin
    if (!$value$plusargs("scope=%d",tc_scope)) $fatal("scope");
    $display("SCOPE %0d",tc_scope);
end
function automatic logic [1:0] tc_group(input logic [30:0] a);
    return (a[30:3]==28'h195) ? 0 : ((a>=31'hbd0 && a<31'hd1c) ? 1 : 2);
endfunction
longint unsigned look[3],train[3],hits[3],thits[3],ldiff[3],tdiff[3];
always @(posedge clk) if (!rst) begin
    if (IN_predValid) begin
        automatic integer j=int'(tc_group(IN_predAddr));
        look[j]++;
        if (IN_predHistory[31:12]==IN_predHistory[19:0]) hits[j]++;
        if (IN_predHistory[31:0]!=tc_pred_view[3][31:0]) ldiff[j]++;
    end
    if (IN_writeValid) begin
        automatic integer k=int'(tc_group(IN_writeAddr));
        train[k]++;
        if (IN_writeHistory[31:12]==IN_writeHistory[19:0]) thits[k]++;
        if (IN_writeHistory[31:0]!=tc_write_view[3][31:0]) tdiff[k]++;
    end
end
final begin
    for (integer i=0;i<3;i++)
        $display("GROUP %0d %0d %0d %0d %0d %0d %0d",i,look[i],hits[i],ldiff[i],train[i],thits[i],tdiff[i]);
end
""")
for v in ('pred','write'):
    old=f'tc_{v}_view[tc_i] = tc_short_enabled ?'
    assert s.count(old)==1
    s=s.replace(old,old[:-1]+f"&& tc_scope[5'(tc_group(IN_{v}Addr))] ?")
p.write_text(s)
