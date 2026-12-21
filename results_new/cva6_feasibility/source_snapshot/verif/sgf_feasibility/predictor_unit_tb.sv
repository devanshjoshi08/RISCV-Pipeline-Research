// SPDX-License-Identifier: Solderpad-2.1

module predictor_unit_tb;
  localparam int XLEN = 64;
  localparam int FETCH_WIDTH = 2;
  localparam int HIST_BITS = 6;

  logic clk = 1'b0;
  logic rst_n = 1'b0;
  logic clear, squash;
  logic [FETCH_WIDTH-1:0] pred_is_branch, pred_accept;
  logic [FETCH_WIDTH-1:0][XLEN-1:0] pred_pc;
  logic resolve_valid, resolve_taken, resolve_mispredict;
  logic [XLEN-1:0] resolve_pc;
  logic [HIST_BITS-1:0] resolve_checkpoint;

  logic [FETCH_WIDTH-1:0] b_valid, b_taken, c_valid, c_taken;
  logic [FETCH_WIDTH-1:0][HIST_BITS-1:0] b_checkpoint, c_checkpoint;
  logic [HIST_BITS-1:0] b_committed, b_speculative, c_committed, c_speculative;

  int unsigned checks;
  int unsigned recovery_with_accept_checks;
  int unsigned squash_with_resolve_checks;

  always #5 clk = ~clk;

  gshare_sgf #(.XLEN(XLEN), .FETCH_WIDTH(FETCH_WIDTH), .SPECULATIVE_GHR(1'b0)) dut_b (
      .clk_i(clk), .rst_ni(rst_n), .clear_i(clear), .squash_i(squash),
      .pred_is_branch_i(pred_is_branch), .pred_accept_i(pred_accept), .pred_pc_i(pred_pc),
      .pred_valid_o(b_valid), .pred_taken_o(b_taken), .pred_checkpoint_o(b_checkpoint),
      .resolve_valid_i(resolve_valid), .resolve_pc_i(resolve_pc),
      .resolve_taken_i(resolve_taken), .resolve_mispredict_i(resolve_mispredict),
      .resolve_checkpoint_i(resolve_checkpoint), .committed_ghr_o(b_committed),
      .speculative_ghr_o(b_speculative)
  );

  gshare_sgf #(.XLEN(XLEN), .FETCH_WIDTH(FETCH_WIDTH), .SPECULATIVE_GHR(1'b1)) dut_c (
      .clk_i(clk), .rst_ni(rst_n), .clear_i(clear), .squash_i(squash),
      .pred_is_branch_i(pred_is_branch), .pred_accept_i(pred_accept), .pred_pc_i(pred_pc),
      .pred_valid_o(c_valid), .pred_taken_o(c_taken), .pred_checkpoint_o(c_checkpoint),
      .resolve_valid_i(resolve_valid), .resolve_pc_i(resolve_pc),
      .resolve_taken_i(resolve_taken), .resolve_mispredict_i(resolve_mispredict),
      .resolve_checkpoint_i(resolve_checkpoint), .committed_ghr_o(c_committed),
      .speculative_ghr_o(c_speculative)
  );

  task automatic check(input logic condition, input string message);
    checks++;
    if (!condition) $fatal(1, "check %0d failed: %s", checks, message);
  endtask

  task automatic tick;
    @(posedge clk);
    #1;
  endtask

  task automatic idle_inputs;
    clear = 1'b0;
    squash = 1'b0;
    pred_is_branch = '0;
    pred_accept = '0;
    pred_pc = '0;
    resolve_valid = 1'b0;
    resolve_pc = '0;
    resolve_taken = 1'b0;
    resolve_mispredict = 1'b0;
    resolve_checkpoint = '0;
  endtask

  task automatic reset_duts;
    idle_inputs();
    rst_n = 1'b0;
    repeat (2) tick();
    rst_n = 1'b1;
    tick();
  endtask

  task automatic train_index_zero(input logic outcome, input logic [1:0] expected_counter);
    idle_inputs();
    resolve_valid = 1'b1;
    resolve_pc = 64'h100;
    resolve_taken = outcome;
    resolve_checkpoint = 6'b0;
    tick();
    check(dut_b.pht_q[0] == expected_counter && dut_c.pht_q[0] == expected_counter,
          "two-bit counter transition");
  endtask

  initial begin
    checks = 0;
    recovery_with_accept_checks = 0;
    squash_with_resolve_checks = 0;
    reset_duts();

    // Reset initializes every two-bit counter weakly not taken (01).
    pred_is_branch = 2'b11;
    pred_pc[0] = 64'h100;
    pred_pc[1] = 64'h102;
    #1;
    check(b_valid == 2'b11 && c_valid == 2'b11, "conditional-only prediction valid");
    check(b_taken == 2'b00 && c_taken == 2'b00, "PHT reset to weak not taken");

    // Exercise all state/outcome edges of the two-bit saturating counter.
    train_index_zero(1'b0, 2'b00); // 01 --NT--> 00
    train_index_zero(1'b0, 2'b00); // 00 --NT--> 00
    train_index_zero(1'b1, 2'b01); // 00 --T --> 01
    train_index_zero(1'b1, 2'b10); // 01 --T --> 10
    train_index_zero(1'b1, 2'b11); // 10 --T --> 11
    train_index_zero(1'b1, 2'b11); // 11 --T --> 11
    train_index_zero(1'b0, 2'b10); // 11 --NT--> 10
    train_index_zero(1'b0, 2'b01); // 10 --NT--> 01

    // Return histories and the PHT to their architectural clear state before
    // the history-directed scenarios below.
    idle_inputs();
    clear = 1'b1;
    tick();
    idle_inputs();

    // Stall: merely seeing a branch must not advance speculative history.
    pred_accept = 2'b00;
    tick();
    check(c_speculative == 6'b0, "stalled branches do not advance C history");

    // Train checkpoint zero at PC 0x100 taken: 01 -> 10.  Resolution advances
    // committed history in both profiles, independently of prediction accepts.
    idle_inputs();
    resolve_valid = 1'b1;
    resolve_pc = 64'h100;
    resolve_taken = 1'b1;
    resolve_checkpoint = 6'b0;
    tick();
    check(b_committed == 6'b1 && c_committed == 6'b1, "taken resolve advances committed GHR");
    check(c_speculative == 6'b0, "correct resolve leaves C speculative GHR intact");
    check(dut_b.pht_q[0] == 2'b10 && dut_c.pht_q[0] == 2'b10,
           "taken training increments checkpoint-indexed counter");

    // Two accepted slots use pre-slot history in order.  Slot zero is taken
    // from the trained entry; slot one sees checkpoint 1 and predicts NT.
    idle_inputs();
    pred_is_branch = 2'b11;
    pred_accept = 2'b11;
    pred_pc[0] = 64'h100;
    pred_pc[1] = 64'h104;
    #1;
    check(c_checkpoint[0] == 6'b0 && c_taken[0], "C slot zero uses pre-slot history");
    check(c_checkpoint[1] == 6'b1 && !c_taken[1], "C slot one observes slot-zero outcome");
    check(b_checkpoint[0] == 6'b1 && b_checkpoint[1] == 6'b1,
           "B uses resolved history for every slot");
    tick();
    check(c_speculative == 6'b000010, "back-to-back accepts advance C in order");
    check(b_speculative == b_committed, "B ignores prediction-time acceptance");

    // Lookup previews both valid slots without using acceptance.  Only the
    // accepted prefix changes clocked state when the later slot stalls.
    idle_inputs();
    pred_is_branch = 2'b11;
    pred_accept = 2'b01;
    // Live speculative history is 2; PC bits [6:1] == 2 selects entry zero.
    pred_pc[0] = 64'h004;
    pred_pc[1] = 64'h104;
    #1;
    check(c_checkpoint[0] == 6'b000010 && c_checkpoint[1] == 6'b000101,
          "lookup cascade is independent of slot acceptance");
    tick();
    check(c_speculative == 6'b000101,
          "stalled later slot does not enter clocked speculative history");

    // Restore C to the resolved state before the resolution-directed checks.
    idle_inputs();
    squash = 1'b1;
    tick();
    check(c_speculative == c_committed, "prefix-stall cleanup restores resolved history");

    // Not-taken resolution decrements 10 -> 01 at the carried checkpoint,
    // even though the live histories now differ from that checkpoint.
    idle_inputs();
    resolve_valid = 1'b1;
    resolve_pc = 64'h100;
    resolve_taken = 1'b0;
    resolve_checkpoint = 6'b0;
    tick();
    check(dut_b.pht_q[0] == 2'b01 && dut_c.pht_q[0] == 2'b01,
           "not-taken trains at carried checkpoint");

    // Re-train entry zero taken so the recovery collision below includes a
    // younger predicted-one outcome rather than an all-zero default stream.
    idle_inputs();
    resolve_valid = 1'b1;
    resolve_pc = 64'h100;
    resolve_taken = 1'b1;
    resolve_checkpoint = 6'b0;
    tick();
    check(dut_c.pht_q[0] == 2'b10, "prepared predicted-one recovery collision");

    // A miss recovers from committed history and overrides same-cycle younger
    // accepted branches.  The resolving branch still trains and commits.
    idle_inputs();
    pred_is_branch = 2'b11;
    pred_accept = 2'b11;
    // Current C history is 1, so PC bits [6:1] == 1 selects trained index 0.
    pred_pc[0] = 64'h002;
    pred_pc[1] = 64'h124;
    resolve_valid = 1'b1;
    resolve_pc = 64'h108;
    resolve_taken = 1'b1;
    resolve_mispredict = 1'b1;
    resolve_checkpoint = c_committed;
    begin
      logic [HIST_BITS-1:0] expected_recovery;
      #1;
      check(c_taken[0], "younger same-cycle branch predicts taken before recovery");
      expected_recovery = {c_committed[HIST_BITS-2:0], 1'b1};
      tick();
      check(c_speculative == expected_recovery, "mispredict recovery overrides accepts");
      recovery_with_accept_checks++;
    end

    // A non-branch squash restores speculative state without clearing the PHT.
    // If a conditional resolve shares the cycle, its commit is retained.
    idle_inputs();
    squash = 1'b1;
    resolve_valid = 1'b1;
    resolve_pc = 64'h140;
    resolve_taken = 1'b0;
    resolve_checkpoint = c_committed;
    begin
      logic [HIST_BITS-1:0] expected_commit;
      expected_commit = {c_committed[HIST_BITS-2:0], 1'b0};
      tick();
      check(c_committed == expected_commit && c_speculative == expected_commit,
             "squash restores through same-cycle committed resolution");
      squash_with_resolve_checks++;
    end
    check(dut_c.pht_q[0] == 2'b10, "squash does not clear PHT");

    // Native predictor clear has priority over resolve and restores 01/zero.
    idle_inputs();
    clear = 1'b1;
    resolve_valid = 1'b1;
    resolve_taken = 1'b1;
    tick();
    check(c_committed == 0 && c_speculative == 0, "clear resets histories");
    check(dut_c.pht_q[0] == 2'b01, "clear resets PHT and overrides training");

    check(recovery_with_accept_checks == 1, "covered recovery with accepted predictions");
    check(squash_with_resolve_checks == 1, "covered squash with valid resolution");
    $display("PASS predictor_unit_tb: %0d checks", checks);
    $finish;
  end
endmodule
