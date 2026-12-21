module TestRecent;
    logic clk, rst, rotate, confirm, request, match, allow;
    logic [9:0] index;
    logic [15:0] phase;
    RecentConflict dut(.*);
    int checks;
    task automatic tick;
        #1 clk=1; #1 clk=0;
    endtask
    task automatic reset;
        request=0; index=0; rst=1; tick(); rst=0;
    endtask
    task automatic send(input int key, input logic expectMatch);
        request=(key>=0);
        index=key[9:0];
        #1;
        if (request && match!==expectMatch) $fatal(1,"bad match for %d",key);
        if (allow!==(request && (!confirm || expectMatch))) $fatal(1,"bad admission");
        checks++;
        tick();
    endtask
    initial begin
        checks=0; clk=0; rotate=0; confirm=1; reset();
        send(0,0); send(0,1); send(1023,0);
        repeat (200) send(-1,0);
        send(0,1);
        reset(); send(0,0);
        // Three intervening requests preserve the previous witness.
        send(1,0); send(2,0); send(3,0); send(0,1);
        // Four requests evict the previous witness, even if repeated.
        send(1,1); send(1,1); send(1,1); send(1,1); send(0,0);
        confirm=0; reset();
        send(0,0); send(0,1); send(1023,0);
        rotate=1; reset(); request=1;
        for (int i=0; i<65537; ++i) begin
            #1;
            if (!allow || phase!==i[15:0]) $fatal(1,"rotation error");
            tick();
        end
        $display("PASS %0d checks and 65537 rotating cycles",checks);
        $finish;
    end
endmodule
