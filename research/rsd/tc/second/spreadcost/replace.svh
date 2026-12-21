// Independent distance-to-mask wiring. The template is the low 12 bits.
function automatic [31:0] spread_oracle(input [63:0] x);
    logic [6:0] n;
    logic [4:0] d;
    n = suffix(x);
    d = n>=63 ? 5'd0 : 7'd63-n;
    spread_oracle=x[31:0];
    if (n>=32)
        spread_oracle[31:24] = x[31:24] ^ {d[2],2'b11,d[4:3],1'b0,d[1:0]};
endfunction
function automatic extra(input [63:0] x);
    extra=suffix(x)>=32 && x[0];
endfunction
