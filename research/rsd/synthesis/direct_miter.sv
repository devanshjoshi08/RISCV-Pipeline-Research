module direct_miter #(parameter integer STYLE=1)(
    input wire [29:0] h, input wire y0,y1,en0,en1, output wire bad
);
    wire [29:0] a,b,c;
    ahead #(30,22,2,2,0) reference(h,y0,y1,en0,en1,a);
    direct30 #(STYLE) candidate(h,y0,y1,en0,en1,b);
    netlist mapped(h,y0,y1,en0,en1,c);
    assign bad=(a!=b)||(a!=c);
endmodule
