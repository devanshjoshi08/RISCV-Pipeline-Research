module fold_check;
    reg [63:0] h,s,expected;
    reg [30:0] pc,wpc;
    reg [19:0] ctl;
    reg [84:0] rk[0:2],wk[0:2];
    wire [63:0] actual[0:2],gates[0:2];
    wire [84:0] r[0:2],w[0:2],gr[0:2],gw[0:2];
    fold_stride s0(h,s,pc,wpc,ctl,actual[0],r[0],w[0]);
    fold_code s1(h,s,pc,wpc,ctl,actual[1],r[1],w[1]);
    fold_shuffled s2(h,s,pc,wpc,ctl,actual[2],r[2],w[2]);
    mapped_stride m0(h,s,pc,wpc,ctl,gates[0],gr[0],gw[0]);
    mapped_code m1(h,s,pc,wpc,ctl,gates[1],gr[1],gw[1]);
    mapped_shuffled m2(h,s,pc,wpc,ctl,gates[2],gr[2],gw[2]);
    integer f,n,m,i;
    initial begin
        f=$fopen("fold_vectors.txt","r");
        for(i=0;i<1179;i=i+1) begin
            n=$fscanf(f,"%h %h %h %h %h %h",h,s,pc,wpc,ctl,expected);
            if(n!=6) $fatal(1,"header");
            for(m=0;m<3;m=m+1) begin
                n=$fscanf(f,"%h %h",rk[m],wk[m]);
                if(n!=2) $fatal(1,"truncated");
            end
            #1;
            for(m=0;m<3;m=m+1) begin
                if({actual[m],r[m],w[m]}!=={expected,rk[m],wk[m]}) $fatal(1,"RTL %0d %0d",i,m);
                if({gates[m],gr[m],gw[m]}!=={expected,rk[m],wk[m]}) $fatal(1,"gates %0d %0d",i,m);
            end
        end
        n=$fscanf(f,"%h",h);
        if(n>0 || !$feof(f)) $fatal(1,"unexpected trailing data");
        $display("PASS 1179 vectors including 64 basis vectors x three folds x RTL and gates");
        $finish;
    end
endmodule
