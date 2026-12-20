// Direct W=30, k=22, p=2, saturating candidate generator.
// STYLE 1 shares the decoded age, STYLE 2 uses explicit parallel borrow,
// STYLE 3 precomputes age arithmetic in the four possible pair orientations.
module early30 #(parameter integer STYLE=1)(
    input wire [29:0] h, output wire [29:0] s0, s1, s00, s01
);
    wire repeat20 = h[19:2]==h[17:0];
    wire repeat21 = h[20:2]==h[18:0];
    wire repeat22 = h[21:2]==h[19:0];
    wire repeat28 = h[27:2]==h[25:0];
    wire repeat29 = h[28:2]==h[26:0];
    wire rich = repeat22 && h[29]==h[1];
    wire [7:0] old_ref = {4{h[1],h[0]}};
    wire [7:0] one_ref = {4{h[0],h[1]}};
    wire [6:0] phase_field=h[28:22];
    wire [6:0] age = phase_field ^ old_ref[6:0];
    wire [6:0] after_one, after_two;
    generate
        if (STYLE==1) begin : subtract
            assign after_one = one_ref[6:0] ^ ((|age) ? age-7'd1 : 7'd0);
            assign after_two = old_ref[6:0] ^ ((|age[6:1]) ? age-7'd2 : 7'd0);
        end else if (STYLE==2) begin : borrow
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
            assign after_one = phase_field ^ b1 ^ {7{h[0]^h[1]}};
            assign after_two = phase_field ^ b2;
        end else begin : oriented
            wire [6:0] d1[0:3], d2[0:3];
            for (genvar i=0; i<4; i=i+1) begin : orientation
                localparam [7:0] R={4{i[1],i[0]}};
                localparam [7:0] N={4{i[0],i[1]}};
                wire [6:0] a=phase_field ^ R[6:0];
                assign d1[i]=N[6:0] ^ ((|a) ? a-7'd1 : 7'd0);
                assign d2[i]=R[6:0] ^ ((|a[6:1]) ? a-7'd2 : 7'd0);
            end
            assign after_one = d1[h[1:0]];
            assign after_two = d2[h[0]]; // continuation through 0 requires h[1] == 0
        end
    endgenerate

    // A mismatch immediately exits rich state via the decoded bits.
    // On entry the all-ones age complements all seven motif bits.
    // Two events with entry on the first event instead complement six.
    wire [7:0] exit1 = rich ? one_ref : h[28:21];
    wire [7:0] exit2 = rich ? old_ref : h[27:20];
    wire [7:0] stay1 = rich ? {h[0],after_one} :
                       repeat29 ? {h[0],~one_ref[6:0]} :
                       {repeat21 ? ~h[0] : h[28],h[27:21]};
    wire [7:0] stay2 = rich ? {h[1],after_two} :
                       repeat28 ? {h[1],~old_ref[6:1],old_ref[0]^(!repeat29)} :
                       {repeat20 ? ~h[1] : h[27],h[26:20]};
    assign s0  = {h[1] ? exit1 : stay1,h[20:0],1'b0};
    assign s1  = {h[1] ? stay1 : exit1,h[20:0],1'b1};
    assign s00 = {h[1:0]==2'b00 ? stay2 : exit2,h[19:0],2'b00};
    assign s01 = {h[1:0]==2'b01 ? stay2 : exit2,h[19:0],2'b01};
endmodule

module direct30 #(parameter integer STYLE=1)(
    input wire [29:0] h, input wire y0,y1,en0,en1, output wire [29:0] q
);
    wire [29:0] s0,s1,s00,s01;
    early30 #(STYLE) build(h,s0,s1,s00,s01);
    select5 #(30) select_late(h,s0,s1,s00,s01,y0,y1,en0,en1,q);
endmodule
