`timescale 1ns/1ps
`include "rvfi_types.svh"

// Whole-core RVFI testbench.  This intentionally instantiates ariane/cva6,
// never a branch unit or a behavioural predictor substitute.
module core_directed_tb;
  localparam logic [63:0] BootAddr = 64'h8000_0000;
  localparam int MemBytes = 16*1024;
  localparam config_pkg::cva6_cfg_t CVA6Cfg = build_config_pkg::build_config(cva6_config_pkg::cva6_cfg);
  localparam type rvfi_instr_t = `RVFI_INSTR_T(CVA6Cfg);
  localparam type rvfi_csr_elmt_t = `RVFI_CSR_ELMT_T(CVA6Cfg);
  localparam type rvfi_csr_t = `RVFI_CSR_T(CVA6Cfg, rvfi_csr_elmt_t);
  localparam type rvfi_to_iti_t = `RVFI_TO_ITI_T(CVA6Cfg);
  localparam type rvfi_probes_instr_t = `RVFI_PROBES_INSTR_T(CVA6Cfg);
  localparam type rvfi_probes_csr_t = `RVFI_PROBES_CSR_T(CVA6Cfg);
  localparam type rvfi_probes_t = struct packed { rvfi_probes_csr_t csr; rvfi_probes_instr_t instr; };

  logic clk = 0, rst_ni = 0;
  always #5 clk = ~clk;
  logic [7:0] mem [0:MemBytes-1];
  ariane_axi::req_t req;
  ariane_axi::resp_t rsp;
  rvfi_probes_t probes;
  rvfi_instr_t [CVA6Cfg.NrCommitPorts-1:0] rvfi;
  rvfi_csr_t rvfi_csr;
  rvfi_to_iti_t rvfi_to_iti;
  logic [31:0] read_delay, delay_count;
  logic read_pending, read_fault;
  logic [63:0] read_addr; logic [7:0] read_left; logic [3:0] read_id;
  logic write_seen; logic [63:0] signature;
  logic branch_resolved, branch_retired, exception_seen, stall_branch_observed;
  logic branch_resolved_prev, ghr_update_observed;
  logic [5:0] ghr_before_resolve;
  int branch_resolution_count, direction_miss_count;
  string image, test_name;
  int cycles, retired, expected_signature, held_ar_cycles;
  logic saw_held_ar;

  ariane #(.CVA6Cfg(CVA6Cfg), .rvfi_probes_instr_t(rvfi_probes_instr_t),
           .rvfi_probes_csr_t(rvfi_probes_csr_t), .rvfi_probes_t(rvfi_probes_t),
           .noc_req_t(ariane_axi::req_t), .noc_resp_t(ariane_axi::resp_t)) dut (
    .clk_i(clk), .rst_ni(rst_ni), .boot_addr_i(BootAddr), .hart_id_i('0),
    .irq_i('0), .ipi_i(1'b0), .time_irq_i(1'b0), .debug_req_i(1'b0),
    .rvfi_probes_o(probes), .noc_req_o(req), .noc_resp_i(rsp));

  cva6_rvfi #(.CVA6Cfg(CVA6Cfg), .rvfi_instr_t(rvfi_instr_t), .rvfi_csr_t(rvfi_csr_t),
              .rvfi_probes_instr_t(rvfi_probes_instr_t), .rvfi_probes_csr_t(rvfi_probes_csr_t),
              .rvfi_probes_t(rvfi_probes_t), .rvfi_to_iti_t(rvfi_to_iti_t)) rvfi_adapter (
    .clk_i(clk), .rst_ni(rst_ni), .rvfi_probes_i(probes), .rvfi_instr_o(rvfi),
    .rvfi_to_iti_o(rvfi_to_iti), .rvfi_csr_o(rvfi_csr));

  function automatic [63:0] load64(input [63:0] addr);
    integer k; begin
      load64 = '0;
      for (k = 0; k < 8; k++) if ((addr-BootAddr+k) < MemBytes) load64[k*8 +: 8] = mem[addr-BootAddr+k];
    end
  endfunction

  // One outstanding AXI read is enough for a deterministic tiny memory.  The
  // +read_delay option provides real bus backpressure for core_stalled.
  always_ff @(posedge clk) begin
    rsp <= '0; rsp.aw_ready <= 1'b1; rsp.w_ready <= 1'b1; rsp.ar_ready <= !read_pending;
    if (!rst_ni) begin read_pending <= 0; read_fault <= 0; delay_count <= 0; write_seen <= 0; end
    else begin
      if (!read_pending && req.ar_valid && rsp.ar_ready) begin
        read_pending <= 1; read_addr <= req.ar.addr; read_left <= req.ar.len;
        read_id <= req.ar.id; delay_count <= read_delay;
        read_fault <= (test_name == "late_fault") &&
                      (req.ar.addr >= BootAddr + 64'h2000) &&
                      (req.ar.addr <  BootAddr + 64'h2040);
        if ((test_name == "late_fault") &&
            (req.ar.addr >= BootAddr + 64'h2000) &&
            (req.ar.addr <  BootAddr + 64'h2040))
          $display("AXI_FAULT_REQUEST addr=%016h len=%0d", req.ar.addr, req.ar.len);
      end
      if (read_pending && delay_count != 0) delay_count <= delay_count - 1;
      else if (read_pending) begin
        rsp.r_valid <= 1; rsp.r.id <= read_id; rsp.r.data <= load64(read_addr);
        rsp.r.resp <= read_fault ? axi_pkg::RESP_SLVERR : axi_pkg::RESP_OKAY;
        rsp.r.last <= (read_left == 0);
        if (read_fault)
          $display("AXI_FAULT_RESPONSE addr=%016h last=%0d", read_addr, read_left == 0);
        if (req.r_ready) begin
          if (read_left == 0) read_pending <= 0;
          else begin read_left <= read_left - 1; read_addr <= read_addr + 8; end
        end
      end
      if (req.aw_valid && req.w_valid && req.aw.addr == BootAddr + 64'h1000) begin
        signature <= req.w.data; write_seen <= 1;
      end
    end
  end

  always_ff @(posedge clk) begin : rvfi_trace
    integer p;
    if (rst_ni) begin
      cycles <= cycles + 1;
      branch_resolved_prev <= 1'b0;
      if (branch_resolved_prev) begin
        $display("GHR_AFTER_RESOLVE test=%s cycle=%0d committed=%02h speculative=%02h",
                 test_name, cycles, dut.i_cva6.i_frontend.sgf_committed_ghr,
                 dut.i_cva6.i_frontend.sgf_speculative_ghr);
        if (dut.i_cva6.i_frontend.sgf_committed_ghr != ghr_before_resolve)
          ghr_update_observed <= 1'b1;
      end
      if (req.ar_valid && !rsp.ar_ready) begin saw_held_ar <= 1; held_ar_cycles <= held_ar_cycles + 1; end
      if (dut.i_cva6.resolved_branch.valid &&
          dut.i_cva6.resolved_branch.cf_type == ariane_pkg::Branch) begin
        branch_resolved <= 1;
        branch_resolved_prev <= 1'b1;
        ghr_before_resolve <= dut.i_cva6.i_frontend.sgf_committed_ghr;
        branch_resolution_count <= branch_resolution_count + 1;
        if (dut.i_cva6.resolved_branch.is_mispredict)
          direction_miss_count <= direction_miss_count + 1;
        $display("BRANCH_RESOLVE test=%s cycle=%0d pc=%016h taken=%0d mispredict=%0d sequence=%0d sgf_resolve=%0d committed_before=%02h speculative_before=%02h",
                 test_name, cycles, dut.i_cva6.resolved_branch.pc,
                 dut.i_cva6.resolved_branch.is_taken,
                 dut.i_cva6.resolved_branch.is_mispredict,
                 dut.i_cva6.resolved_branch.sgf_sequence,
                 dut.i_cva6.i_frontend.sgf_resolve_valid,
                 dut.i_cva6.i_frontend.sgf_committed_ghr,
                 dut.i_cva6.i_frontend.sgf_speculative_ghr);
      end
      if (probes.instr.ex_commit_valid) begin
        if ((test_name == "branch_followed_exception" &&
             probes.instr.ex_commit_cause == 64'd2) ||
            (test_name == "late_fault" &&
             probes.instr.ex_commit_cause == 64'd4))
          exception_seen <= 1;
        $display("EXCEPTION_COMMIT test=%s cycle=%0d cause=%016h flush_ex=%0d committed_before=%02h speculative_before=%02h",
                 test_name, cycles, probes.instr.ex_commit_cause,
                 dut.i_cva6.flush_ctrl_ex,
                 dut.i_cva6.i_frontend.sgf_committed_ghr,
                 dut.i_cva6.i_frontend.sgf_speculative_ghr);
      end
      for (p = 0; p < CVA6Cfg.NrCommitPorts; p++) if (rvfi[p].valid[0]) begin
        retired <= retired + 1;
        $display("RVFI test=%s order=%0d pc=%016h insn=%08h rd=%0d wdata=%016h trap=%0d", test_name, rvfi[p].order[63:0], rvfi[p].pc_rdata[63:0], rvfi[p].insn[31:0], rvfi[p].rd_addr[4:0], rvfi[p].rd_wdata[63:0], rvfi[p].trap[0]);
        if (rvfi[p].insn[31:0] inside {32'h06300193, 32'h06200193})
          $fatal(1, "wrong-path marker retired at pc=%016h", rvfi[p].pc_rdata[63:0]);
        if ((rvfi[p].mem_addr[63:0] == BootAddr + 64'h1000) && (rvfi[p].mem_wmask != '0)) begin
          // This is the committed architectural store, not an AXI observation;
          // a write-back D-cache may issue the physical write much later.
          if (rvfi[p].mem_wdata[63:0] != expected_signature) $fatal(1, "signature got=%0d expected=%0d", rvfi[p].mem_wdata[63:0], expected_signature);
          if ((test_name == "stalled") && !stall_branch_observed)
            $fatal(1, "stalled test never held a dynamic branch at issue");
          if ((test_name == "not_taken" || test_name == "correct") &&
              (branch_resolution_count != 1 || direction_miss_count != 0))
            $fatal(1, "correct-not-taken scenario did not resolve as predicted");
          if ((test_name == "taken" || test_name == "mispredict" ||
               test_name == "stalled") &&
              (branch_resolution_count != 1 || direction_miss_count != 1))
            $fatal(1, "taken weak-NT scenario did not produce one direction miss");
          if (test_name == "back_to_back" &&
              (branch_resolution_count != 2 || direction_miss_count != 1))
            $fatal(1, "back-to-back scenario did not resolve correct-NT then taken miss");
          if ((test_name == "branch_followed_exception" || test_name == "late_fault") && !exception_seen)
            $fatal(1, "test reached handler signature without an architectural exception");
          if (test_name == "late_fault") begin
            if (!branch_resolved || branch_retired || !ghr_update_observed)
              $fatal(1, "late-fault witness requires predictor update by a resolved but unretired younger branch");
            $display("LATE_FAULT_EVIDENCE branch_resolved=%0d branch_retired=%0d ghr_update_before_kill=%0d",
                     branch_resolved, branch_retired, ghr_update_observed);
          end
          $display("SIGNATURE test=%s value=%016h retired=%0d cycles=%0d held_ar=%0d branch_resolves=%0d direction_misses=%0d",
                   test_name, rvfi[p].mem_wdata[63:0], retired, cycles,
                   held_ar_cycles, branch_resolution_count, direction_miss_count);
          $finish;
        end
        if ((test_name == "late_fault") && (rvfi[p].insn[31:0][6:0] == 7'h63)) branch_retired <= 1;
      end
      if (cycles > 50000) $fatal(1, "timeout test=%s", test_name);
    end
  end

  initial begin
    if (!$value$plusargs("image=%s", image)) $fatal(1, "pass +image=<byte hex>");
    if (!$value$plusargs("test=%s", test_name)) $fatal(1, "pass +test=<name>");
    if (!$value$plusargs("expected=%d", expected_signature)) expected_signature = -1;
    if (!$value$plusargs("read_delay=%d", read_delay)) read_delay = 0;
    $readmemh(image, mem); cycles = 0; retired = 0; held_ar_cycles = 0;
    saw_held_ar = 0; branch_resolved = 0; branch_retired = 0;
    exception_seen = 0; stall_branch_observed = 0;
    branch_resolved_prev = 0; ghr_update_observed = 0; ghr_before_resolve = 0;
    branch_resolution_count = 0; direction_miss_count = 0; rsp = '0;
    repeat (8) @(posedge clk); @(negedge clk); rst_ni = 1;
    // Accelerator backpressure is the architectural issue-stage stall input.
    // Inject it after fetch starts so core_stalled exercises issue ownership.
    if (test_name == "stalled") begin
      wait (dut.i_cva6.issue_entry_valid_id_issue[0] &&
            dut.i_cva6.issue_entry_id_issue[0].fu == ariane_pkg::CTRL_FLOW);
      force dut.i_cva6.stall_acc_id = 1'b1;
      stall_branch_observed = 1'b1;
      repeat (4) @(posedge clk);
      if (!dut.i_cva6.issue_entry_valid_id_issue[0] ||
          dut.i_cva6.issue_entry_id_issue[0].fu != ariane_pkg::CTRL_FLOW)
        $fatal(1, "forced issue stall did not retain the branch at the issue head");
      release dut.i_cva6.stall_acc_id;
      $display("ISSUE_STALL branch_at_head=1 cycles=4");
    end
  end
endmodule
