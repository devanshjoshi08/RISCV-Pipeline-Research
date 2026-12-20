// Further direct candidates. Period two means the even and odd positions
// independently form uniform words. Avoid a wide bank of pairwise XORs.
module early30 #(parameter integer STYLE=4)(
    input wire [29:0] h, output wire [29:0] s0, s1, s00, s01
);
    wire [14:0] even,odd;
    for (genvar i=0;i<15;i=i+1) begin : deinterleave
        assign even[i] = h[2*i];
        assign odd[i] = h[2*i+1];
    end
    wire e10=(&even[9:0]) || !(|even[9:0]);
    wire e11=(&even[10:0]) || !(|even[10:0]);
    wire e14=(&even[13:0]) || !(|even[13:0]);
    wire e15=(&even) || !(|even);
    wire o10=(&odd[9:0]) || !(|odd[9:0]);
    wire o11=(&odd[10:0]) || !(|odd[10:0]);
    wire o14=(&odd[13:0]) || !(|odd[13:0]);
    wire repeat20=e10 && o10;
    wire repeat21=e11 && o10;
    wire repeat28=e14 && o14;
    wire repeat29=e15 && o14;
    wire rich=e11 && o11 && (h[29]==h[1]);
    wire [7:0] r0={4{h[1],h[0]}};
    wire [7:0] r1={4{h[0],h[1]}};
    wire [6:0] age=h[28:22]^r0[6:0];
    wire [6:0] d1,d2;
    generate
        if (STYLE==4) begin : subtract
            assign d1=r1[6:0] ^ ((|age) ? age-7'd1 : 7'd0);
            assign d2=r0[6:0] ^ ((|age[6:1]) ? age-7'd2 : 7'd0);
        end else begin : borrow
            wire [6:0] b1, b2;
            assign b1[0]=|age;
            assign b2[0]=age==7'd1;
            assign b2[1]=|age[6:1];
            for (genvar i=1; i<=6; i=i+1) begin : prefix1
                assign b1[i]=!(|age[i-1:0]) && (|age[6:i]);
            end
            for (genvar j=2; j<=6; j=j+1) begin : prefix2
                assign b2[j]=!(|age[j-1:1]) && (|age[6:j]);
            end
            assign d1 = h[28:22] ^ b1 ^ {7{h[0]^h[1]}};
            assign d2 = h[28:22] ^ b2;
        end
    endgenerate

    // Compute normal and extended cases in parallel, then select by rich.
    function automatic [7:0] prefix(input logic two, input logic y);
        logic match, suffix_hit, entering;
        logic [7:0] shifted, refbits, cont, entry;
        logic [7:0] normal,extended;
        match=two ? (!h[1] && y==h[0]) : y==h[1];
        suffix_hit=two ? repeat20 : repeat21;
        entering=two ? repeat28 : repeat29;
        shifted=two ? h[27:20] : h[28:21];
        refbits=two ? r0 : r1;
        cont=two ? {h[1],d2} : {h[0],d1};
        entry=two ? {h[1],~r0[6:1],r0[0]^(!repeat29)} : {h[0],~r1[6:0]};
        extended=match ? cont : refbits;
        normal[7]=(match && suffix_hit) ? (refbits[7]^(!entering)) : shifted[7];
        normal[6:0]=(match && entering) ? entry[6:0] : shifted[6:0];
        if (STYLE==6) begin
            prefix[7] = (rich && refbits[7])
                      || (!rich && match && suffix_hit && (refbits[7]^(!entering)))
                      || (!rich && !(match && suffix_hit) && shifted[7]);
            prefix[6:0] = ({7{rich && match}} & cont[6:0])
                        | ({7{rich && !match}} & refbits[6:0])
                        | ({7{!rich && match && entering}} & entry[6:0])
                        | ({7{!rich && !(match && entering)}} & shifted[6:0]);
        end else prefix=rich ? extended : normal;
    endfunction

    assign s0  = {prefix(0,0),h[20:0],1'b0};
    assign s1  = {prefix(0,1),h[20:0],1'b1};
    assign s00 = {prefix(1,0),h[19:0],2'b00};
    assign s01 = {prefix(1,1),h[19:0],2'b01};
endmodule
module direct30 #(parameter integer STYLE=4)(
    input wire [29:0] h, input wire y0,y1,en0,en1, output wire [29:0] q
);
    wire [29:0] s0,s1,s00,s01;
    early30 #(STYLE) build(h,s0,s1,s00,s01);
    select5 #(30) select_late(h,s0,s1,s00,s01,y0,y1,en0,en1,q);
endmodule
