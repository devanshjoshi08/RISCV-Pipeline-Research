// Spec from 157 real input bits and a fresh bit. Restrict the implementation,
// not the stream. Include *all* divisors in the wider reference sets. The
// implementation uses a smaller subset (and opposite priority for ties).
module invariant(input wire [156:0] past, input wire y, output wire bad);
    `include "phase.svh"
    `include "union.svh"
    localparam integer mode = `MODE;
    localparam integer requested = mode==31 ? 6 :
                                  mode==40 ? 62 :
                                  mode==41 ? 8190 :
                                  4190;  // 1,2,3,4,6,12
    function automatic [29:0] spec(input logic [156:0] x);
        logic [156:0] diff;
        logic [6:0] extra;
        logic ok;
        integer p, j;
        begin
            spec = x[29:0];
            for (p=12; p>0; p=p-1) if ((requested >> p) & 1) begin
                // Each new mismatch stops this candidate's suffix. After an
                // exact W-bit match count valid extra outcomes in unary order.
                diff = x ^ (x << p);
                extra = 0;
                ok = 1;
                for (j=30; j<157; j=j+1) begin
                    ok = ok && !diff[j];
                    if (ok) extra = j-29;
                end
                if ((diff[21:0]>>p)==0) begin
                    if (diff[29:22] != 0)
                        spec = {~x[29%p],x[28:0]};
                    else if (mode == 39)
                        spec = x[29:0];
                    else
                        spec = x[29:0] ^ {1'b0,(7'd127-extra),22'b0};
                end
            end
        end
    endfunction
    // Observe the recovered most-recent bits, separately from raw stream spec.
    function automatic [28:0] recover(input logic [29:0] z);
        logic [30:0] r;
        begin
            r = tc_template(z,requested);
            recover = r[30] && r[29]==z[29] ? r[28:0] : z[28:0];
        end
    endfunction
    wire [156:0] after = {past[155:0],y};
    wire [29:0] h = spec(past);
    wire [29:0] actual = mode==31 ? phase_next(h,y,30,22,2,1) :
                         mode==38 ? phase_next(h,y,30,22,12,1) :
                         mode==39 ? phase_next(h,y,30,22,12,3) :
                         mode==40 ? tc_next(h,y,56) :
                                    tc_next(h,y,8064);
    wire [29:0] expected = spec(after);
    assign bad = (spec(157'b0) != 0) || (actual != expected)
               || (recover(h) != past[28:0]) || (recover(actual) != after[28:0]);
endmodule
