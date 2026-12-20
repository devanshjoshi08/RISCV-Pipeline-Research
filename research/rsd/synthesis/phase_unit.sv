module phase_unit(
    input logic [29:0] h,
    input logic y,
    input int w, k, p, policy,
    output logic [29:0] result
);
    `include "phase.svh"
    assign result = phase_next(h,y,w,k,p,policy);
endmodule
