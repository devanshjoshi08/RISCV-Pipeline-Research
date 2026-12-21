// Compare the extracted simulator bank loops to the static map, both ports.
module compare(input [63:0] h,s, input [30:0] p,q, input [19:0] c, output bad);
    wire [63:0] n0,n1;
    wire [84:0] r0,r1,w0,w1;
    sim src(h,s,p,q,c,n0,r0,w0);
    mapped_tag ua(h,s,p,q,c,n1,r1,w1);
    assign bad={n0,r0,w0}!={n1,r1,w1};
endmodule
