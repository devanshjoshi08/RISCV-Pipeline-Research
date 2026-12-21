// The smallest mismatch position, or 64 on a full match. Bit 0 is newest.
function automatic [6:0] suffix(input [63:0] x);
    integer j;
    suffix = 64;
    for (j=63; j>=12; j=j-1)
        if (x[j]!=x[j-12]) suffix=j;
endfunction

function automatic [31:0] oracle_literal(input [63:0] x);
    logic [6:0] n;
    logic [7:0] count;
    n = suffix(x);
    count = n>=63 ? 8'd96 : 8'd159-n;
    oracle_literal = x[31:0];
    if (n>=32) oracle_literal[30:24]=x[30:24]^count[6:0];
endfunction

function automatic [31:0] oracle_quantized(input [63:0] x);
    integer i;
    logic [6:0] n;
    n = suffix(x);
    oracle_quantized=x[31:0];
    for (i=0;i<8;i=i+1)
        if (n>=33+4*i) oracle_quantized[24+i]=~x[24+i];
endfunction
