// Same late selector for all encodings of a given width. The first taken
// enabled conditional stops the second update. The only two-event histories
// that can be appended are therefore 00 and 01.
module select5 #(parameter integer W=10) (
    input wire [W-1:0] h, s0, s1, s00, s01,
    input wire y0, y1, en0, en1,
    output wire [W-1:0] q
);
    wire keep = !en0 && !en1;
    wire one0 = (en0 && !y0 && !en1) || (!en0 && en1 && !y1);
    wire one1 = (en0 && y0) || (!en0 && en1 && y1);
    wire two = en0 && !y0 && en1;
    assign q = ({W{keep}} & h) | ({W{one0}} & s0) | ({W{one1}} & s1)
             | ({W{two && !y1}} & s00) | ({W{two && y1}} & s01);
endmodule

module candidates #(parameter integer W=10, K=5, P=2, ENC=0) (
    input wire [W-1:0] h,
    output wire [W-1:0] s0, s1, s00, s01
);
    `include "advance.svh"
    `include "phase.svh"
    localparam integer A=W-K-1;

    function automatic logic [W-1:0] motif(input logic [W-1:0] u);
        for (integer i=0;i<W;i=i+1) motif[i]=u[i%P];
    endfunction

    // Direct two-step E23 saturation. The low W-1 true bits are decoded
    // once. Two successive full motifs subtract two from the old remaining
    // age if already full, or one from the initial age on the first full hit.
    function automatic logic [W-1:0] phase_pair(input logic [W-1:0] u, input logic y);
        logic [W-1:0] ref0, decoded, first, last, ideal;
        logic [A-1:0] age, left;
        logic full0, full1;
        ref0 = motif(u);
        full0 = (u[W-1] == ref0[W-1]) && (u[K-1:0] == ref0[K-1:0]);
        decoded = full0 ? ref0 : u;
        first = {decoded[W-2:0],1'b0};
        full1 = first == motif(first);
        last = {decoded[W-3:0],1'b0,y};
        ideal = motif(last);
        age = u[W-2:K] ^ ref0[W-2:K];
        if (ENC==3) left = {A{1'b0}};
        else if (!full1) left = {A{1'b1}};
        else if (!full0) left = {A{1'b1}} - 1'b1;
        else left = (age > 1) ? age - A'(2) : {A{1'b0}};
        if (last[K-1:0] != ideal[K-1:0]) phase_pair = last;
        else if (last != ideal) phase_pair = {~ideal[W-1],last[W-2:0]};
        else phase_pair = ideal ^ {1'b0,left,{K{1'b0}}};
    endfunction

    generate
        if (ENC==0) begin : raw
            assign s0={h[W-2:0],1'b0};
            assign s1={h[W-2:0],1'b1};
            assign s00={h[W-3:0],2'b00};
            assign s01={h[W-3:0],2'b01};
        end else if (ENC==1) begin : modulo4
            assign s0=next10(h,0,5);
            assign s1=next10(h,1,5);
            assign s00= (|h[1:0]) ? {h[7:0],2'b00} :
                      !(|h[3:0]) ? {h[9:4]+6'd2,4'b0} :
                      !(|h[2:0]) ? 10'd16 : 10'b0;
            assign s01={s0[8:0],1'b1};
        end else begin : phase
            assign s0=W'(phase_next(30'(h),0,W,K,P,(ENC==3)?3:1));
            assign s1=W'(phase_next(30'(h),1,W,K,P,(ENC==3)?3:1));
            assign s00=phase_pair(h,0);
            assign s01=phase_pair(h,1);
        end
    endgenerate
endmodule

module ahead #(parameter integer W=10, K=5, P=2, ENC=0, EARLY=1) (
    input wire [W-1:0] h,
    input wire y0, y1, en0, en1,
    output wire [W-1:0] q
);
    `include "advance.svh"
    `include "phase.svh"
    function automatic logic [W-1:0] update(input logic [W-1:0] u, input logic bit_in);
        if (ENC==0) update = {u[W-2:0],bit_in};
        else if (ENC==1) update = W'(next10(10'(u),bit_in,5));
        else update = W'(phase_next(30'(u),bit_in,W,K,P,(ENC==3)?3:1));
    endfunction

    generate
        if (EARLY==1) begin : precompute
            wire [W-1:0] s0, s1, s00, s01;
            candidates #(W,K,P,ENC) build(h,s0,s1,s00,s01);
            select5 #(W) select_late(h,s0,s1,s00,s01,y0,y1,en0,en1,q);
        end else begin : chain
            wire [W-1:0] mid = en0 ? update(h,y0) : h;
            assign q=(en1 && !(en0 && y0)) ? update(mid,y1) : mid;
        end
    endgenerate
endmodule
