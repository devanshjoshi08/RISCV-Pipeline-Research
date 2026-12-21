// The reference length12, encode, tc_step64 and recover functions are spliced in by verify.py.
module properties(input [63:0] h, input y, output bad);
    // REFERENCE
    function automatic [190:0] witness(input [63:0] v);
        reg [190:0] x;
        reg [7:0] n;
        n=8'd191-{1'b0,(v[62:56]^{v[2:0],v[11:8]})};
        x={127'b0,v};
        if(v[55:12]==v[43:0] && v[63]==v[3]) begin
            for(integer j=0;j<191;j=j+1)
                x[j]=v[j%12]^(n==8'(j));
        end
        witness=x;
    endfunction
    function automatic [7:0] fold(input [63:0] v);
        reg [7:0] r;
        r=0;
        for(integer j=0;j<8;j=j+1) r=r ^ v[j*8+:8];
        fold=r;
    endfunction
    wire [190:0] x=witness(h);
    wire [70:0] d=recover(h);
    wire rich=h[55:12]==h[43:0] && h[63]==h[3];
    wire [63:0] u=64'd0, v=(64'd1<<56), r=64'd1, s=64'd1 | (64'd1<<63);
    assign bad=(encode(x)!=h) || (x[55:0]!=h[55:0]) ||
        (!rich && x[62:0]!=h[62:0]) || (x[0]!=x[12] && h!=x[63:0]) ||
        (d!={length12(x),x[62:0]}) ||
        ((fold(u)^fold(v))!=8'h01) || (tc_step64(u,y,1)!=tc_step64(v,y,1)) ||
        ((fold(r)^fold(s))!=8'h80) || (tc_step64(r,y,1)!=tc_step64(s,y,1));
endmodule
