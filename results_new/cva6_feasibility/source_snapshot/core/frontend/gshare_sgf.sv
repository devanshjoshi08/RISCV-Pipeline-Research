// SPDX-License-Identifier: Solderpad-2.1

// Small gshare predictor used by the SGF feasibility experiment.
//
// SPECULATIVE_GHR=0 is profile B: prediction and training use the resolved
// (committed) history at lookup.  SPECULATIVE_GHR=1 is profile C: accepted
// conditional predictions advance a speculative history, while resolution
// independently advances the committed history.  Both profiles train the PHT
// at the history checkpoint carried with the branch.
module gshare_sgf #(
    parameter int unsigned XLEN = 64,
    parameter int unsigned FETCH_WIDTH = 2,
    parameter int unsigned HIST_BITS = 6,
    parameter int unsigned PHT_ENTRIES = 64,
    parameter bit SPECULATIVE_GHR = 1'b1
) (
    input  logic                                      clk_i,
    input  logic                                      rst_ni,
    // Native predictor flush: clear the table and both histories.
    input  logic                                      clear_i,
    // Non-branch pipeline squash: discard speculative history only.
    input  logic                                      squash_i,

    // Slots are in increasing program order.  pred_accept_i affects only the
    // clocked speculative update; prediction lookup is independent of it.
    input  logic [FETCH_WIDTH-1:0]                    pred_is_branch_i,
    input  logic [FETCH_WIDTH-1:0]                    pred_accept_i,
    input  logic [FETCH_WIDTH-1:0][XLEN-1:0]          pred_pc_i,
    output logic [FETCH_WIDTH-1:0]                    pred_valid_o,
    output logic [FETCH_WIDTH-1:0]                    pred_taken_o,
    output logic [FETCH_WIDTH-1:0][HIST_BITS-1:0]     pred_checkpoint_o,

    // resolve_valid_i denotes a resolved conditional branch not killed by an
    // older event.  It is earlier than architectural retirement in CVA6.
    input  logic                                      resolve_valid_i,
    input  logic [XLEN-1:0]                           resolve_pc_i,
    input  logic                                      resolve_taken_i,
    input  logic                                      resolve_mispredict_i,
    input  logic [HIST_BITS-1:0]                      resolve_checkpoint_i,

    output logic [HIST_BITS-1:0]                      committed_ghr_o,
    output logic [HIST_BITS-1:0]                      speculative_ghr_o
);

  localparam int unsigned INDEX_BITS = $clog2(PHT_ENTRIES);

  logic [1:0] pht_q [PHT_ENTRIES];
  logic [HIST_BITS-1:0] committed_ghr_q, committed_ghr_d;
  logic [HIST_BITS-1:0] speculative_ghr_q, speculative_ghr_d;
  logic [INDEX_BITS-1:0] resolve_index;

  function automatic logic [HIST_BITS-1:0] shift_history(
      input logic [HIST_BITS-1:0] history,
      input logic                 outcome
  );
    shift_history = {history[HIST_BITS-2:0], outcome};
  endfunction

  function automatic logic [INDEX_BITS-1:0] gshare_index(
      input logic [XLEN-1:0]      pc,
      input logic [HIST_BITS-1:0] history
  );
    // CVA6 supports compressed instructions, so bit 1 is the first useful PC
    // bit.  pred_pc_i is the individual instruction PC, not the fetch-block PC.
    gshare_index = pc[HIST_BITS:1] ^ history;
  endfunction

  initial begin
    if (HIST_BITS < 2) $fatal(1, "gshare_sgf requires HIST_BITS >= 2");
    if (PHT_ENTRIES != (1 << HIST_BITS))
      $fatal(1, "gshare_sgf requires PHT_ENTRIES == 2**HIST_BITS");
  end

  always_comb begin : lookup_and_history
    automatic logic [HIST_BITS-1:0] lookup_history;
    automatic logic [HIST_BITS-1:0] accepted_history;

    lookup_history = SPECULATIVE_GHR ? speculative_ghr_q : committed_ghr_q;
    accepted_history = speculative_ghr_q;
    pred_valid_o = pred_is_branch_i;
    pred_taken_o = '0;
    pred_checkpoint_o = '0;

    for (int unsigned slot = 0; slot < FETCH_WIDTH; slot++) begin
      pred_checkpoint_o[slot] = lookup_history;
      pred_taken_o[slot] = pht_q[gshare_index(pred_pc_i[slot], lookup_history)][1];
      // Preview every valid conditional in program order.  This path cannot
      // use consumed/accept because CVA6 derives consumption from predicted
      // control flow, which would create a combinational cycle.
      if (SPECULATIVE_GHR && pred_is_branch_i[slot])
        lookup_history = shift_history(lookup_history, pred_taken_o[slot]);
      if (SPECULATIVE_GHR && pred_is_branch_i[slot] && pred_accept_i[slot])
        accepted_history = shift_history(accepted_history, pred_taken_o[slot]);
    end

    committed_ghr_d = committed_ghr_q;
    if (resolve_valid_i)
      committed_ghr_d = shift_history(committed_ghr_q, resolve_taken_i);

    if (!SPECULATIVE_GHR) begin
      speculative_ghr_d = committed_ghr_d;
    end else if (resolve_valid_i && resolve_mispredict_i) begin
      // Recovery overrides all same-cycle prediction advances.  In-order CVA6
      // resolution makes committed_ghr_q the pre-branch resolved history.
      speculative_ghr_d = committed_ghr_d;
    end else if (squash_i) begin
      // Preserve a valid same-cycle conditional resolution (no kill commit).
      speculative_ghr_d = committed_ghr_d;
    end else begin
      speculative_ghr_d = accepted_history;
    end
  end

  assign resolve_index = gshare_index(resolve_pc_i, resolve_checkpoint_i);
  assign committed_ghr_o = committed_ghr_q;
  assign speculative_ghr_o = speculative_ghr_q;

  always_ff @(posedge clk_i or negedge rst_ni) begin
    if (!rst_ni) begin
      committed_ghr_q <= '0;
      speculative_ghr_q <= '0;
      for (int unsigned entry = 0; entry < PHT_ENTRIES; entry++)
        pht_q[entry] <= 2'b01;
    end else if (clear_i) begin
      committed_ghr_q <= '0;
      speculative_ghr_q <= '0;
      for (int unsigned entry = 0; entry < PHT_ENTRIES; entry++)
        pht_q[entry] <= 2'b01;
    end else begin
      committed_ghr_q <= committed_ghr_d;
      speculative_ghr_q <= speculative_ghr_d;
      if (resolve_valid_i) begin
        unique case (pht_q[resolve_index])
          2'b00: pht_q[resolve_index] <= resolve_taken_i ? 2'b01 : 2'b00;
          2'b01: pht_q[resolve_index] <= resolve_taken_i ? 2'b10 : 2'b00;
          2'b10: pht_q[resolve_index] <= resolve_taken_i ? 2'b11 : 2'b01;
          2'b11: pht_q[resolve_index] <= resolve_taken_i ? 2'b11 : 2'b10;
          default: pht_q[resolve_index] <= 2'b01;
        endcase
      end
    end
  end

`ifndef SYNTHESIS
  // These properties capture the two priority rules on which integration
  // depends: recovery beats speculative acceptance, and squash cannot discard
  // a valid conditional resolution.
  property p_mispredict_recovery_overrides_advance;
    @(posedge clk_i) disable iff (!rst_ni || clear_i)
      SPECULATIVE_GHR && resolve_valid_i && resolve_mispredict_i
      |=> speculative_ghr_q == shift_history($past(committed_ghr_q), $past(resolve_taken_i));
  endproperty
  assert property (p_mispredict_recovery_overrides_advance);

  property p_squash_does_not_kill_commit;
    @(posedge clk_i) disable iff (!rst_ni || clear_i)
      squash_i && resolve_valid_i
      |=> committed_ghr_q == shift_history($past(committed_ghr_q), $past(resolve_taken_i));
  endproperty
  assert property (p_squash_does_not_kill_commit);
`endif

endmodule
