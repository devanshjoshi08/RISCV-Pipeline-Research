module test #(parameter N=2048);
    reg clk=0, rst=1;
    reg [8:0] reset_index;
    reg [31:0] pc_out=0,rw_pc=0,rename_pc=0,btb0=0,btb1=0;
    reg redirect_rw=0,redirect_rename=0,begin_stall=0,reg_stall=0;
    reg [1:0] capture=3,enqueue=3;
    reg [7:0] dispatch_idx=0,issue_idx=0;
    reg service=0,taken=0;
    reg [31:0] update_pc=0;
    reg [29:0] update_h=0, expected_h;
    reg [1:0] btb_hit=0,is_cond=0,update_en=0,valid=0,miss=0,repair_cond=0,exec_taken=0, expected_dir;
    wire [29:0] history_q;
    wire [1:0] direction_q;
    predictor dut(.*);
    integer file,n;
    initial begin
        for(integer i=0;i<512;i=i+1) begin
            reset_index=i[8:0];
            dispatch_idx={i[3:0],i[3:0]};
            #1 clk=1;
            #1 clk=0;
        end
        rst=0;
        file=$fopen("vectors.txt","r");
        for(integer i=0;i<N;i=i+1) begin
            n=$fscanf(file,"%h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h",
                    pc_out,rw_pc,rename_pc,btb0,btb1,redirect_rw,redirect_rename,begin_stall,reg_stall,capture,enqueue,
                    dispatch_idx,issue_idx,service,update_pc,update_h,taken,btb_hit,is_cond,update_en,valid,miss,repair_cond,
                    exec_taken,expected_h,expected_dir);
            if(n!=26) $fatal(1,"missing vector %d",i);
            #1 clk=1;
            #1;
            if(history_q!==expected_h || direction_q!==expected_dir)
                $fatal(1,"cycle %d history %h vs %h directions %b vs %b",i,history_q,expected_h,direction_q,expected_dir);
            clk=0;
        end
        $display("PASS %0d transitions and %0d predictions", N,2*N);
        $finish;
    end
endmodule
