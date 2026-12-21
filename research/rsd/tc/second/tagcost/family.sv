// XOR difference of two eligible keys at one PC, canceling address and 0x60.
module family(input [11:0] s, input [4:0] d, output bad);
    wire [31:0] v={s[7:0]^{3'b000,d},s,s};
    wire [31:0] diff=v^{v[0],v[31:1]};
    wire [7:0] row=v[7:0]^v[15:8]^v[23:16]^v[31:24];
    wire [8:0] tag=diff[8:0]^diff[17:9]^diff[26:18]^{4'b0,diff[31:27]};
    wire [8:0] fixed_tag=tag^{7'b0,d[2],s[0]};
    assign bad=(({row,fixed_tag}==0) != ({s,d}==0));
endmodule
