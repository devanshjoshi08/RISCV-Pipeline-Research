module fold_miter(input wire [63:0] h,s, input wire [30:0] r,w, input wire [19:0] ctl, output wire bad);
    wire [63:0] q[0:3];
    wire [84:0] a[0:3],b[0:3];
    cone #(0) native(h,s,r,w,ctl,q[0],a[0],b[0]);
    fold_stride stride(h,s,r,w,ctl,q[1],a[1],b[1]);
    fold_code sparse(h,s,r,w,ctl,q[2],a[2],b[2]);
    fold_shuffled shuffle(h,s,r,w,ctl,q[3],a[3],b[3]);
    function automatic logic wrong(input logic [84:0] x,y);
        wrong=(x[50:0]!=y[50:0]) || (x[84:68]!=y[84:68]);
    endfunction
    assign bad = q[0]!=q[1] || q[0]!=q[2] || q[0]!=q[3]
        || wrong(a[0],a[1]) || wrong(a[0],a[2]) || wrong(a[0],a[3])
        || wrong(b[0],b[1]) || wrong(b[0],b[2]) || wrong(b[0],b[3]);
endmodule
