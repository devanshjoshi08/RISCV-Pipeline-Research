// STAGE 0 checks the suffix, 1 adds the serviced outcome,
// 2 generates service strobes, 3 is their conventional baseline.
module detector #(parameter ENCODED=0, STAGE=1)
    (input wire [29:0] h, input wire y, service, longest, provider_prediction, final_prediction,
     output wire [3:0] q);
    wire low = h[21:12]==h[9:0];
    wire upper = h[28:22]==h[16:10];
    wire marker = h[29]==h[5];
    wire match = ENCODED ? (low && (marker || upper)) : (h[28:12]==h[16:0]);
    wire departing = match && (y!=h[11]);
    wire both_miss = provider_prediction!=y && final_prediction!=y;
    wire attempt = service && !longest && both_miss;
    wire promote = STAGE==2 && departing && attempt;
    wire suppress_alt = STAGE==2 && departing && longest;
    // q[0] ordinary provider update enabled
    // q[1] alternate updates permitted, subject to existing eligibility
    // q[2] ordinary allocation request
    // q[3] direct request to the longest bank
    assign q = (STAGE==0) ? {3'b0,match} :
               (STAGE==1) ? {3'b0,departing} :
               {promote, attempt && !promote, service && !promote && !suppress_alt, service && !promote};
endmodule
