module invariant(input [29:0] raw, h, input y, output bad);
    `include "phase.svh"
    function automatic logic related(input logic [29:0] r, e);
        logic rich;
        rich=(e[21:12]==e[9:0]) && (e[29]==e[5]);
        related = rich ? (r[21:0]==e[21:0] && r[29:12]==r[17:0]) :
                         (r[28:0]==e[28:0] && r[29:12]!=r[17:0]);
    endfunction
    wire [29:0] rn={raw[28:0],y};
    wire [29:0] en=phase_next(h,y,30,22,12,1);
    wire [3:0] m0,m1,f0,f1;
    detector #(0,0) raw_match(raw,y,1'b0,1'b0,1'b0,1'b0,m0);
    detector #(1,0) enc_match(h,y,1'b0,1'b0,1'b0,1'b0,m1);
    detector #(0,1) raw_exit(raw,y,1'b0,1'b0,1'b0,1'b0,f0);
    detector #(1,1) enc_exit(h,y,1'b0,1'b0,1'b0,1'b0,f1);
    wire literal;
    wire [16:0] eq;
    for (genvar i=12;i<29;i=i+1) assign eq[i-12]=raw[i]==raw[i%12];
    assign literal=&eq;
    assign bad= !related(0,0) || m0[0]!=literal || f0[0]!=(literal && raw[11]!=y)
             || (related(raw,h) && (!related(rn,en) || m0!=m1 || f0!=f1));
endmodule
