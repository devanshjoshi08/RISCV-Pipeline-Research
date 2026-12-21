// Both independent branches of the simulator's mode bit, with local mode active.
module compare(input [63:0] h,s, input [30:0] p,q, input [19:0] c, input both, output bad);
    wire [63:0] n0,n1,n2;
    wire [84:0] r0,r1,r2,w0,w1,w2;
    sim src(h,s,p,q,c,both,n0,r0,w0);
    mapped_spread ua(h,s,p,q,c,n1,r1,w1);
    mapped_complete ub(h,s,p,q,c,n2,r2,w2);
    assign bad={n0,r0,w0}!=(both ? {n2,r2,w2} : {n1,r1,w1});
endmodule
