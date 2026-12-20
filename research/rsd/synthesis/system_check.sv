module system_check;
    reg clk=0,rst=1,service=0,taken=0;
    reg [8:0] reset_index;
    reg [31:0] fetch_pc=0, update_pc=0;
    reg [29:0] update_h=0, expected_h;
    reg [1:0] btb_hit=0,is_cond=0,update_en=0,valid=0,miss=0,repair_cond=0,exec_taken=0,expected_dir;
    reg [59:0] saved_h=0;
    wire [1:0] directions,direction_q;
    wire [29:0] history_q,fetch_h;
    integer file,n;
    CompactDirection lookup(.*);
    shell feedback(.*);
    initial begin
        for(integer i=0;i<512;i=i+1) begin
            reset_index=i[8:0];
            #1 clk=1;
            #1 clk=0;
        end
        rst=0;
        file=$fopen("system.txt","r");
        for(integer i=0;i<1024;i=i+1) begin
            n=$fscanf(file,"%h %h %h %h %h %h %h %h %h %h %h %h %h %h %h",
                      fetch_pc,service,update_pc,update_h,taken,btb_hit,is_cond,update_en,valid,miss,
                      repair_cond,exec_taken,saved_h,expected_h,expected_dir);
            if(n!=15) $fatal(1,"missing vector %d",i);
            #1;
            if(fetch_h!==expected_h || directions!==expected_dir)
                $fatal(1,"cycle %d pre-edge h=%h vs %h dir=%b vs %b",i,fetch_h,expected_h,directions,expected_dir);
            clk=1;
            #1;
            if(history_q!==expected_h || direction_q!==expected_dir)
                $fatal(1,"cycle %d register mismatch",i);
            clk=0;
        end
        $display("PASS 1024 mapped whole-block transitions and 2048 predictions");
        $finish;
    end
endmodule
