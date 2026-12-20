module gate_check;
    reg clk=0,rst=1,service=0,taken=0;
    reg [8:0] reset_index;
    reg [31:0] fetch_pc=0, update_pc=0;
    reg [29:0] fetch_h=0,update_h=0;
    reg [1:0] expected;
    wire [1:0] directions;
    integer n,file;
    CompactDirection table_gate(.*);
    initial begin
        for(integer i=0;i<512;i=i+1) begin
            reset_index=i[8:0];
            #1 clk=1;
            #1 clk=0;
        end
        rst=0;
        file=$fopen("vectors.txt","r");
        for(integer i=0;i<2048;i=i+1) begin
            n=$fscanf(file,"%h %h %h %h %h %h %h",fetch_pc,fetch_h,service,update_pc,update_h,taken,expected);
            if(n!=7) $fatal(1,"missing vector %d",i);
            #1;
            if(directions!==expected) $fatal(1,"mismatch %d actual=%b expected=%b",i,directions,expected);
            clk=1;
            #1 clk=0;
        end
        $display("PASS 2048 cycles and 4096 mapped predictions after 512 reset clocks");
        $finish;
    end
endmodule
