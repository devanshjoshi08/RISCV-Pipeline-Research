// Direction-predictor interface tests. Never force internal state.
module Probe;
    localparam bit G = `GUARD;
    logic clk, rst, rv, wv, taken, predicted, alternate;
    logic [30:0] rp, wp;
    BHist_t rh, wh;
    TageID_t provider, id;
    logic pred, alt;
    TagePredictor dut (
        .clk, .rst,
        .IN_predValid(rv), .IN_predAddr(rp), .IN_predHistory(rh),
        .OUT_predTageID(id), .OUT_altPred(alt), .OUT_predTaken(pred),
        .IN_writeValid(wv), .IN_writeAddr(wp), .IN_writeHistory(wh),
        .IN_writeTageID(provider), .IN_writeTaken(taken),
        .IN_writePred(predicted), .IN_writeAltPred(alternate)
    );
    typedef struct packed {TageID_t bank; logic vote; logic backup;} Ticket;
    task automatic tick;
        #1; clk=1; #1; clk=0; #1;
    endtask
    task automatic idle;
        rv=0; wv=0; tick();
    endtask
    task automatic clear_all;
        rst=1; idle(); rst=0;
        repeat (4097) idle();
    endtask
    task automatic lookup(input logic[30:0] a, input BHist_t h, output Ticket t);
        rv=1; rp=a; rh=h; wv=0; tick();
        t='{id,pred,alt};
    endtask
    task automatic train(input logic[30:0] a, input BHist_t h, input Ticket t, input logic act);
        wv=1; wp=a; wh=h; rv=0;
        provider=t.bank; predicted=t.vote; alternate=t.backup; taken=act; tick();
    endtask
    // Wait for the native allocator to select the first available bank.
    task automatic allocate1(input logic[30:0] a, input Ticket t);
        int waits;
        waits=0;
        while (dut.random[3:2]==0 && waits<32) begin idle(); waits++; end
        assert (waits<32 && t.bank==0 && !t.vote);
        train(a,0,t,1);
    endtask
    localparam logic [30:0] A=31'h808, B=31'ha0a, H=31'h800, V=31'ha00;
    Ticket a0,b0,a1,a2,test_vote;

    task automatic displaced(input logic act);
        clear_all();
        lookup(A,0,a0); allocate1(A,a0);
        // Tag is visible to this read before initialization reaches the counter array.
        lookup(A,0,test_vote); assert(test_vote.bank==1 && !test_vote.vote);
        lookup(A,0,test_vote); assert(test_vote.bank==1 && test_vote.vote);
        lookup(B,0,b0); assert(b0.bank==0 && !b0.vote);
        lookup(A,0,a1); assert(a1.bank==1 && a1.vote && !a1.backup);
        allocate1(B,b0); idle();
        lookup(B,0,test_vote); assert(test_vote.bank==1 && test_vote.vote);
        lookup(A,0,test_vote); assert(test_vote.bank==0);
        // Different resident tag, same saved provider key as was read. No write overlap.
        assert(dut.avail[1]);
        train(A,0,a1,act); idle();
        lookup(B,0,test_vote); assert(test_vote.bank==1);
        assert(test_vote.vote==(G || act));
        assert(dut.avail[1]==(G || !act));
        $display("replacement outcome=%b B_vote=%b B_allocatable=%b",act,test_vote.vote,dut.avail[1]);
    endtask

    task automatic adjacent(input logic gap);
        clear_all();
        lookup(H,0,a0); lookup(H,0,a1);
        assert(a0.bank==5 && !a0.vote && a0==a1);
        train(H,0,a0,1);
        if (gap) idle();
        train(H,0,a1,1); idle();
        lookup(H,0,test_vote);
        assert(test_vote.bank==5 && test_vote.vote==gap);
        $display("matching writes gap=%b vote=%b",gap,test_vote.vote);
    endtask

    initial begin
        clk=0; rp=0; wp=0; rh=0; wh=0; provider=0; taken=0; predicted=0; alternate=0;
        $display("guard=%b",G);
        displaced(0);
        displaced(1);
        $display("allocation lookup W+1 N W+2 T");
        adjacent(0);
        adjacent(1);
        // Cold tag-zero hit in bank 5 (64-bit history), then synthesize the
        // later-branch append of an earlier N. No intervening allocation.
        clear_all();
        lookup(H,1,a0); lookup(H,1,a1);
        assert(a0.bank==5 && !a0.vote && a0==a1);
        train(H,2,a0,1); idle(); train(H,2,a1,1); idle();
        lookup(V,0,test_vote);
        assert(test_vote.bank==5 && test_vote.vote==!G);
        $display("appended history V_vote=%b",test_vote.vote);
        // Same tag, different reconstructed row. A current-tag gate passes.
        clear_all();
        lookup(H,64'h3fe,a0); lookup(H,64'h3fe,a1);
        assert(a0.bank==5 && !a0.vote && a0==a1);
        assert(dut.predHashes[4]==8'hf5 && dut.predTags[4]==0);
        train(H,64'h7fc,a0,1); idle(); train(H,64'h7fc,a1,1); idle();
        assert(dut.writeHashes[4]==8'hf3 && dut.writeTags[4]==0);
        lookup(H,64'h7fc,test_vote); assert(test_vote.bank==5 && test_vote.vote);
        lookup(H,64'h3fe,test_vote); assert(test_vote.bank==5 && !test_vote.vote);
        $display("same tag different row source_vote=0 destination_vote=1");
        // B installs a T prediction while A's stale non-init update captures
        // the OLD saturated 00. A's next edge performs no counter assignment.
        clear_all();
        lookup(31'h804,0,b0); lookup(31'h80c,24,a0);
        assert(a0.bank==1 && !a0.vote);
        assert(dut.predHashes[0]==8'h0c && dut.predTags[0]==0);
        allocate1(31'h804,b0);
        train(31'h80c,24,a0,0);
        lookup(31'h804,0,test_vote); assert(test_vote.bank==1 && test_vote.vote);
        lookup(31'h804,0,test_vote); assert(test_vote.bank==1 && test_vote.vote);
        $display("saturated no-op B_votes=11");
        // The oldest three requests miss. Retiring the first installs A.
        // Read A again, then replace A with B and reinstall A using old tickets.
        clear_all();
        lookup(A,0,a0); lookup(B,0,b0); lookup(A,0,a1);
        allocate1(A,a0); idle(); lookup(A,0,a2);
        assert(a2.bank==1 && a2.vote);
        allocate1(B,b0); idle(); lookup(B,0,test_vote); assert(test_vote.bank==1);
        allocate1(A,a1); idle(); lookup(A,0,test_vote);
        assert(test_vote.bank==1 && test_vote.vote);
        train(A,0,a2,0); idle(); lookup(A,0,test_vote);
        // A longer bank may have been allocated, so observe bank 1 directly.
        assert(dut.valid[1] && !dut.predictions[1]);
        $display("A B A final bank1_vote=%b",dut.predictions[1]);
        $display("PASS");
        $finish;
    end
endmodule
