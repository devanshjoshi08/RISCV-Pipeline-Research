// On the eligible domain, XORing two keys at a common PC cancels PC and 0x60.
// s = XOR of the two seeds. d = XOR of the two capped distances.
module family(input [11:0] s, input [4:0] d, output bad);
    wire [7:0] dm={d[2],2'b00,d[4:3],1'b0,d[1:0]};
    wire [31:0] v={s[7:0]^dm,s,s};
    wire [31:0] diff=v^{v[0],v[31:1]};
    wire [7:0] row=v[7:0]^v[15:8]^v[23:16]^v[31:24];
    wire [8:0] tag=diff[8:0]^diff[17:9]^diff[26:18]^{4'b0,diff[31:27]};
    assign bad=(({row,tag}==0) != (d==0 && (s==0 || s==12'hfff)))
        || (({row,tag[8:1],tag[0]^s[0]}==0) != ({s,d}==0));
endmodule
