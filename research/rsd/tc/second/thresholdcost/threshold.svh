function automatic logic [31:0] tc_threshold(input logic [63:0] h);
    tc_threshold = h[31:0] ^ ((h[31:12]==h[19:0]) ? 32'h60000000 : 32'h0);
endfunction
