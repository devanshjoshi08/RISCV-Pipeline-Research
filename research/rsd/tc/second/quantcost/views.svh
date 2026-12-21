// Read/write views only. Neither value can feed the stored history back.
function automatic logic [31:0] tc_literal(input logic [63:0] x);
    logic [31:0] v;
    v=tc_project32({~x[3],x[62:0]});
    v[31]=x[31];
    tc_literal=v;
endfunction

function automatic logic [31:0] tc_quantized(input logic [63:0] x);
    tc_quantized=x[31:0];
    tc_quantized[24]=x[24]^(x[32:12]==x[20:0]);
    tc_quantized[25]=x[25]^(x[36:12]==x[24:0]);
    tc_quantized[26]=x[26]^(x[40:12]==x[28:0]);
    tc_quantized[27]=x[27]^(x[44:12]==x[32:0]);
    tc_quantized[28]=x[28]^(x[48:12]==x[36:0]);
    tc_quantized[29]=x[29]^(x[52:12]==x[40:0]);
    tc_quantized[30]=x[30]^(x[56:12]==x[44:0]);
    tc_quantized[31]=x[31]^(x[60:12]==x[48:0]);
endfunction
