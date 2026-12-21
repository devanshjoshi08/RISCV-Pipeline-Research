// Identical present and saved words, taps and controls. No constraints on inputs.
// This checks structural isolation, including any dependence through hash rotation.
module hash_miter(input wire [63:0] h,s, input wire [30:0] r,w, input wire [19:0] ctl, output wire bad);
    wire [63:0] q[0:3];
    wire [84:0] readkey[0:3], writekey[0:3];
    for(genvar m=0;m<4;m=m+1) begin : arms
        cone #(m) dut(h,s,r,w,ctl,q[m],readkey[m],writekey[m]);
    end
    function automatic logic unchanged(input logic [84:0] a,b,c,d);
        unchanged=(a[67:0]==b[67:0]) && (a[50:0]==d[50:0]) && (a[84:68]==d[84:68])
               && (b[50:0]==c[50:0]) && (b[84:68]==c[84:68]);
    endfunction
    assign bad = q[0]!=q[3] || q[1]!=q[2] || q[0][55:0]!=q[1][55:0]
        || !unchanged(readkey[0],readkey[1],readkey[2],readkey[3])
        || !unchanged(writekey[0],writekey[1],writekey[2],writekey[3]);
endmodule
