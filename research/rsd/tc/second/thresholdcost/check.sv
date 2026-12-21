// Independent single/two-append and 32-bit TAGE hash oracle.
// Every input is arbitrary. The other four banks must equal mapped raw.
module check(input [63:0] h,s, input [30:0] p,q, input [19:0] c, output bad);
    `include "oracle.svh"
    function automatic [16:0] key(input [30:0] pc, input [31:0] v);
        logic [31:0] diff;
        logic [8:0] tag;
        logic [7:0] idx;
        diff=v^{v[0],v[31:1]};
        tag=pc[8:0]^diff[8:0]^diff[17:9]^diff[26:18]^{4'b0,diff[31:27]};
        idx=pc[7:0]^pc[15:8]^pc[23:16]^v[7:0]^v[15:8]^v[23:16]^v[31:24];
        key={tag,idx};
    endfunction
    function automatic [84:0] expected(input [84:0] raw, input [30:0] pc, input [31:0] v);
        expected={raw[84:68],key(pc,v),raw[50:0]};
    endfunction
    wire [63:0] first = (c[1] && c[16:14]>c[13:11]) ? {s[62:0],c[2]} : s;
    wire [63:0] repaired = (c[10:8]>=1 && c[10:8]<=4) ? {first[62:0],~c[8]} : first;
    wire [63:0] read_word = c[0] ? repaired :
          (c[4] && c[5] && !c[6]) ? {h[62:0],c[7]} : h;
    wire [63:0] train_word = c[1] && c[3] && c[19:17]>c[13:11] ? {s[62:0],c[2]} : s;
    // The low bank has 8 row bits and 9 tag bits. Flipping history bits
    // 30 and 29 changes adjacent differences at 30 and 28.
    function automatic [16:0] fixed_delta(input [63:0] x);
        fixed_delta=(suffix(x)>=32) ? {9'h00a,8'h60} : 17'h0;
    endfunction
    wire [63:0] original,next_a;
    wire [84:0] r0,w0,ra,wa;
    mapped_raw u0(h,s,p,q,c,original,r0,w0);
    mapped_threshold ua(h,s,p,q,c,next_a,ra,wa);
    assign bad=original!=read_word || next_a!=read_word
        || r0!=expected(r0,p,read_word[31:0]) || w0!=expected(w0,q,train_word[31:0])
        || ra!=(r0^{17'd0,fixed_delta(read_word),51'd0})
        || wa!=(w0^{17'd0,fixed_delta(train_word),51'd0});
endmodule
