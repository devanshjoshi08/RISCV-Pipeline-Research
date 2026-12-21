function automatic logic [31:0] tc_spread(input logic [63:0] x);
    logic [31:0] v;
    v=tc_literal(x);
    v[31]=x[31]^(v[26]^x[26]);
    v[26]=x[26];
    tc_spread=v;
endfunction
