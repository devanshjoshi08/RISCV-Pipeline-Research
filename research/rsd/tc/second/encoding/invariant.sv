// Each input stream directly specifies the mathematical state. Compare the
// actual append against direct encoding before and after a one-bit shift.
module invariant(input wire [190:0] x,input wire y, output wire bad);
    `include "append.svh"
    `include "project.svh"
    function automatic logic [7:0] length12(input logic [190:0] a);
        logic [7:0] n;
        n=8'd191;
        for(integer i=190;i>=12;i=i-1)
            if(a[i]!=a[i%12]) n=8'(i);
        length12=n;
    endfunction
    function automatic logic [63:0] encode(input logic [190:0] a);
        logic [7:0] n;
        logic [7:0] countdown;
        n=length12(a);
        countdown=8'd191-n;
        encode=a[63:0];
        if(n>=64) encode[62:56]=a[62:56] ^ countdown[6:0];
        else if(n>=56) encode[63]=~a[3];
    endfunction
    function automatic logic [31:0] short_spec(input logic [190:0] a, input logic clip63);
        logic [7:0] n, countdown;
        n=length12(a);
        if(clip63 && n>63) n=63;
        countdown=n>=159 ? 0 : 8'd159-n;
        short_spec=a[31:0];
        if(n>=32) short_spec[30:24]=a[30:24]^countdown[6:0];
        else if(n>=24) short_spec[31]=~a[7];
    endfunction
    function automatic logic [70:0] recover(input logic [63:0] code);
        logic [62:0] raw;
        logic [7:0] n;
        raw=code[62:0];
        n=63;
        for(integer i=62;i>=12;i=i-1)
            if (code[i]!=code[i-12]) n=8'(i);
        if(n>=56 && code[63]==code[3]) begin
            for(integer j=56;j<=62;j=j+1) raw[j]=code[j%12];
            n=8'd191-{1'b0,(raw[62:56]^code[62:56])};
        end
        recover={n,raw};
    endfunction
    wire [190:0] next_stream={x[189:0],y};
    wire [63:0] old=encode(x);
    wire [63:0] actual=tc_step64(old,y,1'b1);
    wire [63:0] actual_raw=tc_step64(x[63:0],y,1'b0);
    assign bad=(encode(191'd0)!=0)
            || (recover(old)!={length12(x),x[62:0]})
            || (actual!=encode(next_stream))
            || (tc_project32(old)!=short_spec(x,1'b0))
            || (tc_project32({~x[3],x[62:0]})!=short_spec(x,1'b1))
            || (tc_project32({1'b1,63'd0})!=32'h60000000)
            || (actual_raw!=next_stream[63:0]);
endmodule
