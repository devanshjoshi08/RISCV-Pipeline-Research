// Simulation-only branch-characterization observer.  This file is included
// inside benchmark_perf_tb and has no connection to a DUT input or output.
//
// Two comparisons are recorded:
//   * independent_b/c: matched B and C reference predictors, independently
//     trained, driven by the exact same accepted-prediction/resolution stream;
//   * active/same_pht_resolved: the active predictor's PHT read once with its
//     normal lookup history and once with resolved history.  On a C-host run,
//     this exactly matches the custom-core characterization methodology.
// Neither reference predictor can affect fetch, recovery, or architectural
// state.

  localparam int unsigned CharHistBits = 6;
  localparam int unsigned CharPhtEntries = 64;
  localparam int unsigned CharLiveSlots = 32;

  typedef struct packed {
    logic [15:0] seq_tag;
    logic [63:0] pc;
    logic [63:0] predict_cycle;
    logic [15:0] unresolved_older;
    logic [5:0] b_ghr;
    logic [5:0] c_ghr;
    logic [5:0] resolved_ghr;
    logic [5:0] speculative_ghr;
    logic [5:0] b_index;
    logic [5:0] c_index;
    logic [1:0] b_counter;
    logic [1:0] c_counter;
    logic       b_pred;
    logic       c_pred;
    logic [5:0] active_index;
    logic [1:0] active_counter;
    logic       active_pred;
    logic [5:0] same_pht_resolved_index;
    logic [1:0] same_pht_resolved_counter;
    logic       same_pht_resolved_pred;
  } char_prediction_t;

  typedef struct packed {
    char_prediction_t prediction;
    logic [63:0] event_id;
    logic [63:0] resolve_cycle;
    logic        update_eligible;
    logic        actual_taken;
    logic        host_mispredict;
    logic        direction_mispredict;
    logic        target_mispredict;
    logic [63:0] predicted_target;
    logic [63:0] actual_target;
    logic        in_measurement_window;
  } char_event_t;

  integer characterization_fd;
  logic [1:0] char_b_pht_q [0:CharPhtEntries-1];
  logic [1:0] char_c_pht_q [0:CharPhtEntries-1];
  logic [CharHistBits-1:0] char_b_resolved_ghr_q;
  logic [CharHistBits-1:0] char_c_resolved_ghr_q;
  logic [CharHistBits-1:0] char_c_speculative_ghr_q;
  logic [63:0] char_cycle_q;
  logic [63:0] char_event_id_q;
  logic [63:0] char_retirement_ordinal_q;
  logic [15:0] char_unresolved_q;

  logic [CharLiveSlots-1:0] char_live_valid_q;
  char_prediction_t char_live_q [0:CharLiveSlots-1];
  logic [CharLiveSlots-1:0] char_pending_valid_q;
  char_event_t char_pending_q [0:CharLiveSlots-1];

  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_b_ghr;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_c_ghr;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_b_index;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_c_index;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][1:0] char_b_counter;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][1:0] char_c_counter;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0] char_b_pred;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0] char_c_pred;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_active_index;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][1:0] char_active_counter;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][5:0] char_same_pht_resolved_index;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0][1:0] char_same_pht_resolved_counter;
  logic [CVA6Cfg.INSTR_PER_FETCH-1:0] char_same_pht_resolved_pred;
  logic [5:0] char_c_accepted_ghr;

  function automatic logic [5:0] char_index(
      input logic [63:0] pc,
      input logic [5:0] history
  );
    char_index = pc[6:1] ^ history;
  endfunction

  function automatic logic [5:0] char_shift_history(
      input logic [5:0] history,
      input logic outcome
  );
    char_shift_history = {history[4:0], outcome};
  endfunction

  function automatic logic [1:0] char_update_counter(
      input logic [1:0] counter,
      input logic outcome
  );
    unique case (counter)
      2'b00: char_update_counter = outcome ? 2'b01 : 2'b00;
      2'b01: char_update_counter = outcome ? 2'b10 : 2'b00;
      2'b10: char_update_counter = outcome ? 2'b11 : 2'b01;
      2'b11: char_update_counter = outcome ? 2'b11 : 2'b10;
      default: char_update_counter = 2'b01;
    endcase
  endfunction

  function automatic string char_winner(
      input logic left_prediction,
      input logic right_prediction,
      input logic actual
  );
    if (left_prediction == right_prediction)
      char_winner = (left_prediction == actual) ? "both_correct" : "both_wrong";
    else if (left_prediction == actual)
      char_winner = "B";
    else
      char_winner = "C";
  endfunction

  task automatic characterization_emit(
      input char_event_t ev,
      input logic eventually_killed,
      input logic [63:0] retirement_ordinal
  );
    logic b_correct;
    logic c_correct;
    logic active_correct;
    logic same_pht_correct;
    if (ev.in_measurement_window) begin
      b_correct = ev.prediction.b_pred == ev.actual_taken;
      c_correct = ev.prediction.c_pred == ev.actual_taken;
      active_correct = ev.prediction.active_pred == ev.actual_taken;
      same_pht_correct = ev.prediction.same_pht_resolved_pred == ev.actual_taken;
      $fwrite(characterization_fd,
          "%s,%s,%0d,%0d,%016h,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%s,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%s,%0d,%0d,%0d,%016h,%016h,%0d,%0d\n",
          workload, variant, ev.event_id, ev.prediction.seq_tag,
          ev.prediction.pc, ev.prediction.predict_cycle,
          ev.resolve_cycle, ev.resolve_cycle-ev.prediction.predict_cycle,
          ev.prediction.unresolved_older, ev.update_eligible,
          ev.prediction.b_ghr, ev.prediction.c_ghr,
          ev.prediction.resolved_ghr, ev.prediction.speculative_ghr,
          ev.prediction.c_ghr != ev.prediction.b_ghr,
          ev.prediction.b_index, ev.prediction.c_index,
          ev.prediction.b_counter, ev.prediction.c_counter,
          ev.prediction.b_pred, ev.prediction.c_pred,
          ev.actual_taken, b_correct, c_correct,
          char_winner(ev.prediction.b_pred, ev.prediction.c_pred,
                      ev.actual_taken),
          ev.prediction.active_index, ev.prediction.active_counter,
          ev.prediction.active_pred, active_correct,
          ev.prediction.same_pht_resolved_index,
          ev.prediction.same_pht_resolved_counter,
          ev.prediction.same_pht_resolved_pred, same_pht_correct,
          char_winner(ev.prediction.same_pht_resolved_pred,
                      ev.prediction.active_pred, ev.actual_taken),
          ev.host_mispredict, ev.direction_mispredict,
          ev.target_mispredict, ev.predicted_target,
          ev.actual_target, eventually_killed, retirement_ordinal);
    end
  endtask

  task automatic characterization_open;
    characterization_fd = $fopen(characterization_path, "w");
    if (characterization_fd == 0)
      $fatal(1, "cannot open characterization file %s", characterization_path);
    $fwrite(characterization_fd,
        "workload,host_variant,event_id,sgf_sequence,pc,predict_cycle,resolve_cycle,age_cycles,unresolved_older,update_eligible,b_ghr,c_ghr,resolved_ghr,speculative_ghr,history_diff,b_index,c_index,b_counter,c_counter,b_pred,c_pred,actual_taken,b_correct,c_correct,independent_winner,active_index,active_counter,active_pred,active_correct,same_pht_resolved_index,same_pht_resolved_counter,same_pht_resolved_pred,same_pht_resolved_correct,same_pht_winner,host_mispredict,direction_mispredict,target_mispredict,predicted_target,actual_target,eventually_killed,retirement_ordinal\n");
  endtask

  task automatic characterization_finalize;
    for (int unsigned slot = 0; slot < CharLiveSlots; slot++) begin
      assert (!char_pending_valid_q[slot] ||
              !char_pending_q[slot].in_measurement_window)
        else $fatal(1, "characterization ended with unresolved retirement status");
    end
    $fclose(characterization_fd);
  endtask

  // Combinational reference lookups use the pre-edge state, just like the
  // functional predictor.  The C preview folds earlier branch slots in program
  // order; its clocked history advances only for accepted slots.
  always_comb begin : characterization_lookup
    automatic logic [5:0] c_lookup_history;
    automatic logic [5:0] c_accepted_history;
    c_lookup_history = char_c_speculative_ghr_q;
    c_accepted_history = char_c_speculative_ghr_q;
    char_b_ghr = '0;
    char_c_ghr = '0;
    char_b_index = '0;
    char_c_index = '0;
    char_b_counter = '0;
    char_c_counter = '0;
    char_b_pred = '0;
    char_c_pred = '0;
    char_active_index = '0;
    char_active_counter = '0;
    char_same_pht_resolved_index = '0;
    char_same_pht_resolved_counter = '0;
    char_same_pht_resolved_pred = '0;
    for (int unsigned slot = 0; slot < CVA6Cfg.INSTR_PER_FETCH; slot++) begin
      char_b_ghr[slot] = char_b_resolved_ghr_q;
      char_c_ghr[slot] = c_lookup_history;
      char_b_index[slot] = char_index(dut.i_cva6.i_frontend.addr[slot],
                                          char_b_resolved_ghr_q);
      char_c_index[slot] = char_index(dut.i_cva6.i_frontend.addr[slot],
                                          c_lookup_history);
      char_b_counter[slot] = char_b_pht_q[char_b_index[slot]];
      char_c_counter[slot] = char_c_pht_q[char_c_index[slot]];
      char_b_pred[slot] = char_b_counter[slot][1];
      char_c_pred[slot] = char_c_counter[slot][1];

      char_active_index[slot] = char_index(dut.i_cva6.i_frontend.addr[slot],
          dut.i_cva6.i_frontend.sgf_checkpoint[slot]);
      char_active_counter[slot] =
          dut.i_cva6.i_frontend.i_gshare_sgf.pht_q[char_active_index[slot]];
      char_same_pht_resolved_index[slot] = char_index(
          dut.i_cva6.i_frontend.addr[slot],
          dut.i_cva6.i_frontend.sgf_committed_ghr);
      char_same_pht_resolved_counter[slot] =
          dut.i_cva6.i_frontend.i_gshare_sgf.pht_q[
              char_same_pht_resolved_index[slot]];
      char_same_pht_resolved_pred[slot] =
          char_same_pht_resolved_counter[slot][1];

      if (dut.i_cva6.i_frontend.is_branch[slot])
        c_lookup_history = char_shift_history(c_lookup_history,
                                               char_c_pred[slot]);
      if (dut.i_cva6.i_frontend.sgf_prediction_accept[slot])
        c_accepted_history = char_shift_history(c_accepted_history,
                                                 char_c_pred[slot]);
    end
    char_c_accepted_ghr = c_accepted_history;
  end

  always_ff @(posedge clk or negedge rst_ni) begin : characterization_state
    automatic int unsigned slot_index;
    automatic int unsigned accepted_count;
    automatic int signed next_unresolved;
    automatic logic raw_conditional_resolve;
    automatic logic eligible_resolve;
    automatic logic c_reference_miss;
    automatic logic [5:0] b_resolved_next;
    automatic logic [5:0] c_resolved_next;
    automatic char_prediction_t prediction_now;
    automatic char_event_t event_now;
    automatic logic committed_same_cycle;
    if (!rst_ni) begin
      char_b_resolved_ghr_q <= '0;
      char_c_resolved_ghr_q <= '0;
      char_c_speculative_ghr_q <= '0;
      char_cycle_q <= '0;
      char_event_id_q <= '0;
      char_retirement_ordinal_q <= '0;
      char_unresolved_q <= '0;
      char_live_valid_q <= '0;
      char_pending_valid_q <= '0;
      for (int unsigned entry = 0; entry < CharPhtEntries; entry++) begin
        char_b_pht_q[entry] <= 2'b01;
        char_c_pht_q[entry] <= 2'b01;
      end
      for (int unsigned entry = 0; entry < CharLiveSlots; entry++) begin
        char_live_q[entry] <= '0;
        char_pending_q[entry] <= '0;
      end
    end else begin
      char_cycle_q <= char_cycle_q + 1'b1;
      raw_conditional_resolve = dut.i_cva6.resolved_branch.valid &&
          (dut.i_cva6.resolved_branch.cf_type == ariane_pkg::Branch);
      eligible_resolve = dut.i_cva6.i_frontend.sgf_resolve_valid;
      accepted_count = 0;

      // The selected reference must exactly reproduce the functional predictor
      // at every accepted conditional.  This is the non-interference/model
      // conformance check for the instrumentation.
      for (int unsigned fetch_slot = 0;
           fetch_slot < CVA6Cfg.INSTR_PER_FETCH; fetch_slot++) begin
        if (dut.i_cva6.i_frontend.sgf_prediction_accept[fetch_slot]) begin
          accepted_count++;
          slot_index = dut.i_cva6.i_frontend.sgf_sequence[fetch_slot][4:0];
          assert (!char_live_valid_q[slot_index])
            else $fatal(1, "characterization live slot reused before resolution");
          assert (!char_pending_valid_q[slot_index])
            else $fatal(1, "characterization tag wrapped onto an unretired event");
          assert (dut.i_cva6.i_frontend.sgf_prediction_taken[fetch_slot] ==
                  char_active_counter[fetch_slot][1])
            else $fatal(1, "observer active-table lookup differs from DUT");
          if (dut.i_cva6.i_frontend.sgf_checkpoint[fetch_slot] ==
              dut.i_cva6.i_frontend.sgf_committed_ghr)
            assert (char_active_counter[fetch_slot] ==
                        char_same_pht_resolved_counter[fetch_slot] &&
                    char_active_counter[fetch_slot][1] ==
                        char_same_pht_resolved_pred[fetch_slot])
              else $fatal(1, "equal histories produced different same-PHT lookups");
          if (CompiledSpeculativeMode) begin
            assert (dut.i_cva6.i_frontend.sgf_prediction_taken[fetch_slot] ==
                    char_c_pred[fetch_slot] &&
                    dut.i_cva6.i_frontend.sgf_checkpoint[fetch_slot] ==
                    char_c_ghr[fetch_slot])
              else $fatal(1, "C reference predictor differs from functional C");
          end else begin
            assert (dut.i_cva6.i_frontend.sgf_prediction_taken[fetch_slot] ==
                    char_b_pred[fetch_slot] &&
                    dut.i_cva6.i_frontend.sgf_checkpoint[fetch_slot] ==
                    char_b_ghr[fetch_slot])
              else $fatal(1, "B reference predictor differs from functional B");
          end
          prediction_now = '0;
          prediction_now.seq_tag =
              dut.i_cva6.i_frontend.sgf_sequence[fetch_slot];
          prediction_now.pc = dut.i_cva6.i_frontend.addr[fetch_slot];
          prediction_now.predict_cycle = char_cycle_q;
          prediction_now.unresolved_older = char_unresolved_q + accepted_count - 1;
          prediction_now.b_ghr = char_b_ghr[fetch_slot];
          prediction_now.c_ghr = char_c_ghr[fetch_slot];
          prediction_now.resolved_ghr =
              dut.i_cva6.i_frontend.sgf_committed_ghr;
          prediction_now.speculative_ghr =
              dut.i_cva6.i_frontend.sgf_speculative_ghr;
          prediction_now.b_index = char_b_index[fetch_slot];
          prediction_now.c_index = char_c_index[fetch_slot];
          prediction_now.b_counter = char_b_counter[fetch_slot];
          prediction_now.c_counter = char_c_counter[fetch_slot];
          prediction_now.b_pred = char_b_pred[fetch_slot];
          prediction_now.c_pred = char_c_pred[fetch_slot];
          prediction_now.active_index = char_active_index[fetch_slot];
          prediction_now.active_counter = char_active_counter[fetch_slot];
          prediction_now.active_pred = char_active_counter[fetch_slot][1];
          prediction_now.same_pht_resolved_index =
              char_same_pht_resolved_index[fetch_slot];
          prediction_now.same_pht_resolved_counter =
              char_same_pht_resolved_counter[fetch_slot];
          prediction_now.same_pht_resolved_pred =
              char_same_pht_resolved_pred[fetch_slot];
          char_live_q[slot_index] <= prediction_now;
          char_live_valid_q[slot_index] <= 1'b1;
        end
      end

      // Capture every conditional resolution, including same-cycle killed
      // resolutions which are ineligible to train.  Eligible events are held
      // until exact sequence-tagged retirement or a later older flush.
      if (raw_conditional_resolve) begin
        slot_index = dut.i_cva6.resolved_branch.sgf_sequence[4:0];
        assert (dut.i_cva6.resolved_branch.sgf_ghr_valid &&
                char_live_valid_q[slot_index])
          else $fatal(1, "resolved conditional lacks characterization metadata");
        assert (char_live_q[slot_index].seq_tag ==
                    dut.i_cva6.resolved_branch.sgf_sequence &&
                char_live_q[slot_index].pc == dut.i_cva6.resolved_branch.pc)
          else $fatal(1, "characterization sequence/PC ownership mismatch");
        event_now = '0;
        event_now.prediction = char_live_q[slot_index];
        event_now.event_id = char_event_id_q;
        event_now.resolve_cycle = char_cycle_q;
        event_now.update_eligible = eligible_resolve;
        event_now.actual_taken = dut.i_cva6.resolved_branch.is_taken;
        event_now.host_mispredict = dut.i_cva6.resolved_branch.is_mispredict;
        event_now.direction_mispredict =
            char_live_q[slot_index].active_pred !=
            dut.i_cva6.resolved_branch.is_taken;
        event_now.target_mispredict =
            dut.i_cva6.resolved_branch.is_mispredict &&
            !event_now.direction_mispredict;
        event_now.predicted_target =
            dut.i_cva6.branch_predict_id_ex.predict_address;
        event_now.actual_target = dut.i_cva6.resolved_branch.target_address;
        event_now.in_measurement_window = measurement_active;
        char_event_id_q <= char_event_id_q + 1'b1;
        char_live_valid_q[slot_index] <= 1'b0;

        if (dut.i_cva6.flush_ctrl_ex) begin
          characterization_emit(event_now, 1'b1, 64'hffff_ffff_ffff_ffff);
        end else begin
          assert (!char_pending_valid_q[slot_index])
            else $fatal(1, "characterization pending slot reused before retirement");
          char_pending_q[slot_index] <= event_now;
          char_pending_valid_q[slot_index] <= 1'b1;
        end
      end

      // Exact scoreboard-carried sequence metadata identifies retirement.
      for (int unsigned port = 0; port < CVA6Cfg.NrCommitPorts; port++) begin
        if (dut.i_cva6.commit_ack_commit_id[port] &&
            !dut.i_cva6.commit_drop_id_commit[port] &&
            !dut.i_cva6.commit_instr_id_commit[port].ex.valid) begin
          if (dut.i_cva6.commit_instr_id_commit[port].bp.sgf_ghr_valid) begin
            slot_index =
                dut.i_cva6.commit_instr_id_commit[port].bp.sgf_sequence[4:0];
            assert (char_pending_valid_q[slot_index])
              else $fatal(1, "retired conditional has no resolved event");
            assert (char_pending_q[slot_index].prediction.seq_tag ==
                        dut.i_cva6.commit_instr_id_commit[port].bp.sgf_sequence &&
                    char_pending_q[slot_index].prediction.pc ==
                        dut.i_cva6.commit_instr_id_commit[port].pc)
              else $fatal(1, "retirement sequence/PC differs from resolution");
            characterization_emit(char_pending_q[slot_index], 1'b0,
                                    char_retirement_ordinal_q);
            char_pending_valid_q[slot_index] <= 1'b0;
          end
          char_retirement_ordinal_q <= char_retirement_ordinal_q + 1'b1;
        end
      end

      // An execute flush kills any already-resolved younger conditional still
      // waiting to retire.  Exclude a same-cycle retiring branch explicitly.
      if (dut.i_cva6.flush_ctrl_ex) begin
        for (int unsigned pending_slot = 0;
             pending_slot < CharLiveSlots; pending_slot++) begin
          committed_same_cycle = 1'b0;
          for (int unsigned port = 0; port < CVA6Cfg.NrCommitPorts; port++) begin
            committed_same_cycle |= dut.i_cva6.commit_ack_commit_id[port] &&
                !dut.i_cva6.commit_drop_id_commit[port] &&
                dut.i_cva6.commit_instr_id_commit[port].bp.sgf_ghr_valid &&
                (dut.i_cva6.commit_instr_id_commit[port].bp.sgf_sequence ==
                 char_pending_q[pending_slot].prediction.seq_tag);
          end
          if (char_pending_valid_q[pending_slot] && !committed_same_cycle) begin
            characterization_emit(char_pending_q[pending_slot], 1'b1,
                                    64'hffff_ffff_ffff_ffff);
            char_pending_valid_q[pending_slot] <= 1'b0;
          end
        end
      end

      // Any frontend redirect discards unresolved younger prediction records;
      // the resolving branch was consumed above before this clear.
      if (dut.i_cva6.flush_ctrl_if) char_live_valid_q <= '0;

      next_unresolved = char_unresolved_q;
      if (raw_conditional_resolve && next_unresolved > 0) next_unresolved--;
      if (dut.i_cva6.flush_ctrl_if) next_unresolved = 0;
      else next_unresolved += accepted_count;
      assert (next_unresolved >= 0 && next_unresolved < CharLiveSlots)
        else $fatal(1, "characterization unresolved-branch count overflow");
      char_unresolved_q <= next_unresolved[15:0];

      b_resolved_next = char_b_resolved_ghr_q;
      c_resolved_next = char_c_resolved_ghr_q;
      if (eligible_resolve) begin
        slot_index = dut.i_cva6.resolved_branch.sgf_sequence[4:0];
        b_resolved_next = char_shift_history(char_b_resolved_ghr_q,
                                              dut.i_cva6.resolved_branch.is_taken);
        c_resolved_next = char_shift_history(char_c_resolved_ghr_q,
                                              dut.i_cva6.resolved_branch.is_taken);
      end

      if (dut.i_cva6.flush_ctrl_bp) begin
        char_b_resolved_ghr_q <= '0;
        char_c_resolved_ghr_q <= '0;
        char_c_speculative_ghr_q <= '0;
        for (int unsigned entry = 0; entry < CharPhtEntries; entry++) begin
          char_b_pht_q[entry] <= 2'b01;
          char_c_pht_q[entry] <= 2'b01;
        end
      end else begin
        char_b_resolved_ghr_q <= b_resolved_next;
        char_c_resolved_ghr_q <= c_resolved_next;
        c_reference_miss = 1'b0;
        if (eligible_resolve) begin
          slot_index = dut.i_cva6.resolved_branch.sgf_sequence[4:0];
          c_reference_miss = char_live_q[slot_index].c_pred !=
                             dut.i_cva6.resolved_branch.is_taken;
          char_b_pht_q[char_live_q[slot_index].b_index] <=
              char_update_counter(char_b_pht_q[char_live_q[slot_index].b_index],
                                  dut.i_cva6.resolved_branch.is_taken);
          char_c_pht_q[char_live_q[slot_index].c_index] <=
              char_update_counter(char_c_pht_q[char_live_q[slot_index].c_index],
                                  dut.i_cva6.resolved_branch.is_taken);
        end
        if ((eligible_resolve &&
             (c_reference_miss || dut.i_cva6.resolved_branch.is_mispredict)) ||
            dut.i_cva6.i_frontend.sgf_squash)
          char_c_speculative_ghr_q <= c_resolved_next;
        else
          char_c_speculative_ghr_q <= char_c_accepted_ghr;
      end

      assert (char_b_resolved_ghr_q == char_c_resolved_ghr_q)
        else $fatal(1, "matched references used different resolved-history updates");
      if (CompiledSpeculativeMode) begin
        assert (dut.i_cva6.i_frontend.sgf_committed_ghr ==
                    char_c_resolved_ghr_q &&
                dut.i_cva6.i_frontend.sgf_speculative_ghr ==
                    char_c_speculative_ghr_q)
          else $fatal(1, "C reference history differs from functional C");
      end else begin
        assert (dut.i_cva6.i_frontend.sgf_committed_ghr ==
                    char_b_resolved_ghr_q)
          else $fatal(1, "B reference history differs from functional B");
      end
    end
  end
