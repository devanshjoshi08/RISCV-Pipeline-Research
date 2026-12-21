// D is the current state XOR. A common input cancels at bit zero.
// R is any XOR of the two corrections to the top byte of a literal shift.
module step(input [63:0] D,input [7:0] R,output bad);
    function automatic [16:0] key(input [63:0] d);
        reg [7:0] row;
        reg [8:0] tag;
        row = 0;
        tag = 0;
        for(integer j=0;j<64;j=j+1) begin
            row[j%8] = row[j%8] ^ d[j];
            tag[j%9] = tag[j%9] ^ d[j] ^ d[(j+1)%64];
        end
        key = {tag,row};
    endfunction
    wire [63:0] shifted = {D[62:0],1'b0} ^ {R,56'b0};
    wire [16:0] current = key(D);
    wire [16:0] successor = key(shifted);
    wire same = !(D[63] | D[0] | (|R));
    wire [16:0] sixteen = key({47'd0,D[16:1],1'b0});
    assign bad = (current == 0 && ((successor == 0) != same))
              || (sixteen == 0 && D[16:1]!=0);
endmodule
