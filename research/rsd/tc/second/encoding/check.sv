module check;
    reg [63:0] h,s,e,f,q[0:3];
    reg [30:0] pc,wpc;
    reg [19:0] ctl;
    reg [84:0] rk[0:3],wk[0:3];
    wire [63:0] actual[0:3],gates[0:3];
    wire [84:0] readkey[0:3],writekey[0:3],gr[0:3],gw[0:3];
    cone #(0) dut0(h,s,pc,wpc,ctl,actual[0],readkey[0],writekey[0]);
    cone #(1) dut1(e,f,pc,wpc,ctl,actual[1],readkey[1],writekey[1]);
    cone #(2) dut2(e,f,pc,wpc,ctl,actual[2],readkey[2],writekey[2]);
    cone #(3) dut3(h,s,pc,wpc,ctl,actual[3],readkey[3],writekey[3]);
    mapped_raw raw(h,s,pc,wpc,ctl,gates[0],gr[0],gw[0]);
    mapped_long lng(e,f,pc,wpc,ctl,gates[1],gr[1],gw[1]);
    mapped_joint jnt(e,f,pc,wpc,ctl,gates[2],gr[2],gw[2]);
    mapped_projection loc(h,s,pc,wpc,ctl,gates[3],gr[3],gw[3]);
    integer file,n,m,total;
    initial begin
        file=$fopen("vectors.txt","r");
        total=0;
        while(total<8913) begin
            n=$fscanf(file,"%h %h %h %h %h %h %h",h,s,e,f,pc,wpc,ctl);
            if(n==7) begin
                for(m=0;m<4;m=m+1) begin
                    n=$fscanf(file,"%h %h %h",q[m],rk[m],wk[m]);
                    if(n!=3) $fatal(1,"truncated vector");
                end
                #1;
                for(m=0;m<4;m=m+1) begin
                    if({q[m],rk[m],wk[m]}!=={actual[m],readkey[m],writekey[m]})
                        $fatal(1,"RTL vector %0d mode %0d",total,m);
                    if({q[m],rk[m],wk[m]}!=={gates[m],gr[m],gw[m]})
                        $fatal(1,"mapped vector %0d mode %0d",total,m);
                end
                total=total+1;
            end else $fatal(1,"vector header");
        end
        n=$fscanf(file,"%h",h);
        if(n>0 || !$feof(file)) $fatal(1,"unexpected trailing data");
        $display("PASS %0d vectors x four modes x RTL and gates, history and 10 hash/tag pairs",total);
        $finish;
    end
endmodule
