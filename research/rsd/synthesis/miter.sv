module miter #(parameter integer W=10,K=5,P=2,ENC=2,EARLY=1) (
    input wire [W-1:0] h, input wire y0,y1,en0,en1, output wire bad
);
    wire [W-1:0] chain, optimized, mapped;
    ahead #(W,K,P,ENC,0) serial(h,y0,y1,en0,en1,chain);
    ahead #(W,K,P,ENC,EARLY) candidate(h,y0,y1,en0,en1,optimized);
    netlist gates(h,y0,y1,en0,en1,mapped);
    assign bad = (chain != optimized) || (chain != mapped);
endmodule
