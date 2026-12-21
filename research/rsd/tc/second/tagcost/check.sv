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
    function automatic [84:0] extra(input [63:0] x);
        logic [6:0] n;
        logic [4:0] d;
        n=suffix(x);
        d=n>=63 ? 5'd0 : 7'd63-n;
        // Tag begins after three 17-bit keys and an eight-bit row.
        extra=n>=32 ? {24'b0,d[2],x[0],59'b0} : 85'b0;
    endfunction
    wire [63:0] original,next_a,next_b;
    wire [84:0] r0,w0,ra,wa,rb,wb;
    mapped_raw u0(h,s,p,q,c,original,r0,w0);
    mapped_literal ua(h,s,p,q,c,next_a,ra,wa);
    mapped_tag ub(h,s,p,q,c,next_b,rb,wb);
    assign bad=original!=read_word || next_a!=read_word || next_b!=read_word
        || r0!=expected(r0,p,read_word[31:0]) || w0!=expected(w0,q,train_word[31:0])
        || ra!=expected(r0,p,oracle_literal(read_word))
        || wa!=expected(w0,q,oracle_literal(train_word))
        || rb!=(ra^extra(read_word)) || wb!=(wa^extra(train_word));
endmodule
