`timescale 1ns/1ps
`include "rvfi_types.svh"

// Full-core benchmark harness for the bounded SGF B/C experiment.  The
// measurement interval is delimited by committed architectural stores:
//   start_addr: value 1, immediately before the workload
//   done_addr:  workload signature, after the workload
// Software places fences around the markers so no workload conditional branch
// can resolve outside this interval.  Predictor events are counted using the
// exact sgf_resolve_valid signal that gates PHT/GHR training in both B and C.
module benchmark_perf_tb;
  localparam logic [63:0] BootAddr = 64'h8000_0000;
  localparam int unsigned MemBytes = 256 * 1024;
  localparam config_pkg::cva6_cfg_t CVA6Cfg =
      build_config_pkg::build_config(cva6_config_pkg::cva6_cfg);
`ifdef SGF_SPECULATIVE
  localparam bit CompiledSpeculativeMode = `SGF_SPECULATIVE;
`else
  localparam bit CompiledSpeculativeMode = 1'b0;
`endif
  localparam type rvfi_instr_t = `RVFI_INSTR_T(CVA6Cfg);
  localparam type rvfi_csr_elmt_t = `RVFI_CSR_ELMT_T(CVA6Cfg);
  localparam type rvfi_csr_t = `RVFI_CSR_T(CVA6Cfg, rvfi_csr_elmt_t);
  localparam type rvfi_to_iti_t = `RVFI_TO_ITI_T(CVA6Cfg);
  localparam type rvfi_probes_instr_t = `RVFI_PROBES_INSTR_T(CVA6Cfg);
  localparam type rvfi_probes_csr_t = `RVFI_PROBES_CSR_T(CVA6Cfg);
  localparam type rvfi_probes_t = struct packed {
    rvfi_probes_csr_t csr;
    rvfi_probes_instr_t instr;
  };

  logic clk = 1'b0;
  logic rst_ni = 1'b0;
  always #5 clk = ~clk;

  logic [7:0] mem [0:MemBytes-1];
  ariane_axi::req_t req;
  ariane_axi::resp_t rsp;
  rvfi_probes_t probes;
  rvfi_instr_t [CVA6Cfg.NrCommitPorts-1:0] rvfi;
  rvfi_csr_t rvfi_csr;
  rvfi_to_iti_t rvfi_to_iti;

  logic read_active_q;
  logic [63:0] read_addr_q;
  logic [7:0] read_beats_q;
  logic [2:0] read_size_q;
  logic [1:0] read_burst_q;
  ariane_axi::id_t read_id_q;

  logic write_active_q;
  logic [63:0] write_addr_q;
  logic [7:0] write_beats_q;
  logic [2:0] write_size_q;
  logic [1:0] write_burst_q;
  ariane_axi::id_t write_id_q;
  logic b_valid_q;
  ariane_axi::id_t b_id_q;

  logic measurement_active;
  longint unsigned measured_cycles;
  longint unsigned measured_instructions;
  longint unsigned measured_branches;
  longint unsigned measured_mispredictions;
  longint unsigned measured_raw_eligible_resolves;

  string image_path;
  string trace_path;
  string characterization_path;
  string workload;
  string variant;
  integer trace_fd;
  logic [63:0] start_addr;
  logic [63:0] done_addr;
  logic [63:0] expected_signature;
  longint unsigned max_cycles;
  longint unsigned wall_cycles;

`ifdef SGF_CHARACTERIZATION
`include "characterization_monitor.svh"
`endif

  ariane #(
      .CVA6Cfg(CVA6Cfg),
      .rvfi_probes_instr_t(rvfi_probes_instr_t),
      .rvfi_probes_csr_t(rvfi_probes_csr_t),
      .rvfi_probes_t(rvfi_probes_t),
      .noc_req_t(ariane_axi::req_t),
      .noc_resp_t(ariane_axi::resp_t)
  ) dut (
      .clk_i(clk),
      .rst_ni(rst_ni),
      .boot_addr_i(BootAddr),
      .hart_id_i('0),
      .irq_i('0),
      .ipi_i(1'b0),
      .time_irq_i(1'b0),
      .debug_req_i(1'b0),
      .rvfi_probes_o(probes),
      .noc_req_o(req),
      .noc_resp_i(rsp)
  );

  cva6_rvfi #(
      .CVA6Cfg(CVA6Cfg),
      .rvfi_instr_t(rvfi_instr_t),
      .rvfi_csr_t(rvfi_csr_t),
      .rvfi_probes_instr_t(rvfi_probes_instr_t),
      .rvfi_probes_csr_t(rvfi_probes_csr_t),
      .rvfi_probes_t(rvfi_probes_t),
      .rvfi_to_iti_t(rvfi_to_iti_t)
  ) rvfi_adapter (
      .clk_i(clk),
      .rst_ni(rst_ni),
      .rvfi_probes_i(probes),
      .rvfi_instr_o(rvfi),
      .rvfi_to_iti_o(rvfi_to_iti),
      .rvfi_csr_o(rvfi_csr)
  );

  function automatic logic address_in_memory(input logic [63:0] address);
    address_in_memory = (address >= BootAddr) &&
                        (address < (BootAddr + MemBytes));
  endfunction

  function automatic logic [63:0] load_bus_word(input logic [63:0] address);
    logic [63:0] aligned;
    aligned = {address[63:3], 3'b000};
    load_bus_word = '0;
    for (int unsigned lane = 0; lane < 8; lane++) begin
      if (address_in_memory(aligned + lane))
        load_bus_word[lane*8 +: 8] = mem[aligned + lane - BootAddr];
    end
  endfunction

  function automatic logic [63:0] next_burst_address(
      input logic [63:0] address,
      input logic [2:0] size,
      input logic [1:0] burst
  );
    // The cache uses FIXED or INCR bursts in this bounded flow.  WRAP is
    // rejected below rather than approximated silently.
    next_burst_address = (burst == axi_pkg::BURST_INCR) ?
                         address + (64'd1 << size) : address;
  endfunction

  // One read and one write transaction may be outstanding. Backpressure keeps
  // this intentionally small model AXI-compliant without reordering traffic.
  always_comb begin
    rsp = '0;
    rsp.ar_ready = !read_active_q;
    rsp.r_valid = read_active_q;
    rsp.r.id = read_id_q;
    rsp.r.data = load_bus_word(read_addr_q);
    rsp.r.resp = address_in_memory(read_addr_q) ?
                 axi_pkg::RESP_OKAY : axi_pkg::RESP_SLVERR;
    rsp.r.last = read_active_q && (read_beats_q == 0);

    rsp.aw_ready = !write_active_q && !b_valid_q;
    rsp.w_ready = write_active_q && !b_valid_q;
    rsp.b_valid = b_valid_q;
    rsp.b.id = b_id_q;
    rsp.b.resp = axi_pkg::RESP_OKAY;
  end

  always_ff @(posedge clk or negedge rst_ni) begin : axi_memory
    logic [63:0] aligned_write_addr;
    if (!rst_ni) begin
      read_active_q <= 1'b0;
      read_addr_q <= '0;
      read_beats_q <= '0;
      read_size_q <= '0;
      read_burst_q <= '0;
      read_id_q <= '0;
      write_active_q <= 1'b0;
      write_addr_q <= '0;
      write_beats_q <= '0;
      write_size_q <= '0;
      write_burst_q <= '0;
      write_id_q <= '0;
      b_valid_q <= 1'b0;
      b_id_q <= '0;
    end else begin
      if (req.ar_valid && rsp.ar_ready) begin
        assert (req.ar.burst != axi_pkg::BURST_WRAP)
          else $fatal(1, "benchmark memory does not support AXI WRAP reads");
        read_active_q <= 1'b1;
        read_addr_q <= req.ar.addr;
        read_beats_q <= req.ar.len;
        read_size_q <= req.ar.size;
        read_burst_q <= req.ar.burst;
        read_id_q <= req.ar.id;
      end else if (rsp.r_valid && req.r_ready) begin
        if (read_beats_q == 0) begin
          read_active_q <= 1'b0;
        end else begin
          read_beats_q <= read_beats_q - 1'b1;
          read_addr_q <= next_burst_address(read_addr_q, read_size_q, read_burst_q);
        end
      end

      if (req.aw_valid && rsp.aw_ready) begin
        assert (req.aw.burst != axi_pkg::BURST_WRAP)
          else $fatal(1, "benchmark memory does not support AXI WRAP writes");
        assert (req.aw.atop == '0)
          else $fatal(1, "benchmark memory does not support AXI atomics");
        write_active_q <= 1'b1;
        write_addr_q <= req.aw.addr;
        write_beats_q <= req.aw.len;
        write_size_q <= req.aw.size;
        write_burst_q <= req.aw.burst;
        write_id_q <= req.aw.id;
      end

      if (req.w_valid && rsp.w_ready) begin
        aligned_write_addr = {write_addr_q[63:3], 3'b000};
        for (int unsigned lane = 0; lane < 8; lane++) begin
          if (req.w.strb[lane]) begin
            assert (address_in_memory(aligned_write_addr + lane))
              else $fatal(1, "AXI write outside benchmark memory: %016h",
                          aligned_write_addr + lane);
            mem[aligned_write_addr + lane - BootAddr] <= req.w.data[lane*8 +: 8];
          end
        end
        assert (req.w.last == (write_beats_q == 0))
          else $fatal(1, "AXI WLAST does not match AWLEN");
        if (write_beats_q == 0) begin
          write_active_q <= 1'b0;
          b_valid_q <= 1'b1;
          b_id_q <= write_id_q;
        end else begin
          write_beats_q <= write_beats_q - 1'b1;
          write_addr_q <= next_burst_address(write_addr_q, write_size_q, write_burst_q);
        end
      end

      if (b_valid_q && req.b_ready) b_valid_q <= 1'b0;
    end
  end

  function automatic logic is_marker_store(
      input rvfi_instr_t entry,
      input logic [63:0] address
  );
    is_marker_store = entry.valid[0] && (entry.mem_wmask != '0) &&
                      (entry.mem_addr[63:0] == address);
  endfunction

  always_ff @(posedge clk or negedge rst_ni) begin : performance_monitor
    longint unsigned cycles_next;
    longint unsigned instructions_next;
    longint unsigned branches_next;
    longint unsigned mispredictions_next;
    longint unsigned raw_resolves_next;
    logic active_next;
    logic raw_eligible_resolve;
    if (!rst_ni) begin
      measurement_active <= 1'b0;
      measured_cycles <= 0;
      measured_instructions <= 0;
      measured_branches <= 0;
      measured_mispredictions <= 0;
      measured_raw_eligible_resolves <= 0;
      wall_cycles <= 0;
    end else begin
      wall_cycles <= wall_cycles + 1;
      active_next = measurement_active;
      cycles_next = measured_cycles;
      instructions_next = measured_instructions;
      branches_next = measured_branches;
      mispredictions_next = measured_mispredictions;
      raw_resolves_next = measured_raw_eligible_resolves;
      raw_eligible_resolve = dut.i_cva6.resolved_branch.valid &&
          (dut.i_cva6.resolved_branch.cf_type == ariane_pkg::Branch) &&
          !dut.i_cva6.flush_ctrl_ex;

      // This equality checks both halves of the update contract.  In
      // particular, missing checkpoint-valid metadata cannot silently suppress
      // training, and a killed/non-conditional resolve cannot train.
      assert (raw_eligible_resolve ==
              dut.i_cva6.i_frontend.sgf_resolve_valid)
        else $fatal(1, "raw conditional eligibility differs from SGF update eligibility");

      if (measurement_active) begin
        cycles_next++;
        if (raw_eligible_resolve) raw_resolves_next++;
        if (dut.i_cva6.i_frontend.sgf_resolve_valid) begin
          branches_next++;
          if (dut.i_cva6.resolved_branch.is_mispredict)
            mispredictions_next++;
        end
      end

      // RVFI ports are already ordered architecturally.  This selected CVA6
      // configuration has one commit port, while this loop keeps the monitor
      // correct if that configuration detail is changed deliberately later.
      for (int unsigned p = 0; p < CVA6Cfg.NrCommitPorts; p++) begin
        if (rvfi[p].valid[0]) begin
          // Exact ordered architectural comparison record from reset through
          // the terminal signature, including setup and both marker stores.
          // pc_wdata is intentionally absent: the pinned CVA6 RVFI adapter
          // never assigns that field.  The retired PC and every integer or
          // memory effect exposed by the adapter are retained.
          $fwrite(trace_fd,
                  "%016h %016h %08h %01h %016h %016h %01h %01h %02h %016h %016h %02h %016h %02h %016h\n",
                  rvfi[p].order[63:0], rvfi[p].pc_rdata[63:0],
                  rvfi[p].insn[31:0], rvfi[p].trap[0],
                  rvfi[p].intr[63:0], rvfi[p].cause[63:0],
                  rvfi[p].mode[1:0], rvfi[p].ixl[1:0],
                  rvfi[p].rd_addr[4:0], rvfi[p].rd_wdata[63:0],
                  rvfi[p].mem_addr[63:0], rvfi[p].mem_rmask[7:0],
                  rvfi[p].mem_rdata[63:0], rvfi[p].mem_wmask[7:0],
                  rvfi[p].mem_wdata[63:0]);
          if (is_marker_store(rvfi[p], start_addr)) begin
            assert (!measurement_active)
              else $fatal(1, "duplicate benchmark start marker");
            assert (rvfi[p].mem_wdata[63:0] == 64'd1)
              else $fatal(1, "bad benchmark start marker value");
            assert (!dut.i_cva6.i_frontend.sgf_resolve_valid)
              else $fatal(1, "conditional resolution overlaps start marker; add a fence");
            measurement_active <= 1'b1;
            active_next = 1'b1;
            cycles_next = 0;
            instructions_next = 0;
            branches_next = 0;
            mispredictions_next = 0;
            raw_resolves_next = 0;
            $display("PERF_START workload=%s variant=%s pc=%016h",
                     workload, variant, rvfi[p].pc_rdata[63:0]);
          end else if (is_marker_store(rvfi[p], done_addr)) begin
            assert (active_next)
              else $fatal(1, "benchmark completion before start marker");
            assert (rvfi[p].mem_wdata[63:0] == expected_signature)
              else $fatal(1, "signature got=%016h expected=%016h",
                          rvfi[p].mem_wdata[63:0], expected_signature);
            assert (raw_resolves_next == branches_next)
              else $fatal(1, "raw/predictor eligible resolution counts differ");
            assert (mispredictions_next <= branches_next)
              else $fatal(1, "conditional mispredictions exceed branches");
`ifdef SGF_CHARACTERIZATION
            characterization_finalize();
`endif
            measurement_active <= 1'b0;
            active_next = 1'b0;
            $display("PERF_RESULT workload=%s variant=%s cycles=%0d instructions=%0d branches=%0d mispredictions=%0d signature=%016h",
                     workload, variant, cycles_next, instructions_next,
                     branches_next, mispredictions_next,
                     rvfi[p].mem_wdata[63:0]);
            $fclose(trace_fd);
            $finish;
          end else if (active_next) begin
            instructions_next++;
            assert (rvfi[p].insn[6:0] != 7'h73)
              else $fatal(1, "SYSTEM/CSR instruction inside measured interval");
          end
        end
      end

      measured_cycles <= cycles_next;
      measured_instructions <= instructions_next;
      measured_branches <= branches_next;
      measured_mispredictions <= mispredictions_next;
      measured_raw_eligible_resolves <= raw_resolves_next;

      if (wall_cycles >= max_cycles)
        $fatal(1, "timeout workload=%s variant=%s active=%0d",
               workload, variant, measurement_active);
    end
  end

  assert property (@(posedge clk) disable iff (!rst_ni)
      dut.i_cva6.flush_ctrl_bp |=>
        (dut.i_cva6.i_frontend.sgf_committed_ghr == '0 &&
         dut.i_cva6.i_frontend.sgf_speculative_ghr == '0))
    else $fatal(1, "host predictor clear did not clear both GHRs");

  initial begin : initialize
    if (!$value$plusargs("image=%s", image_path))
      $fatal(1, "pass +image=<byte hex>");
    if (!$value$plusargs("trace=%s", trace_path))
      $fatal(1, "pass +trace=<architectural trace>");
`ifdef SGF_CHARACTERIZATION
    if (!$value$plusargs("characterization=%s", characterization_path))
      $fatal(1, "pass +characterization=<branch-event CSV>");
`endif
    if (!$value$plusargs("workload=%s", workload))
      $fatal(1, "pass +workload=<name>");
    if (!$value$plusargs("variant=%s", variant))
      $fatal(1, "pass +variant=<baseline|candidate>");
    if (!$value$plusargs("start_addr=%h", start_addr))
      start_addr = BootAddr + 64'h3f008;
    if (!$value$plusargs("done_addr=%h", done_addr))
      done_addr = BootAddr + 64'h3f000;
    if (!$value$plusargs("expected=%h", expected_signature))
      $fatal(1, "pass +expected=<hex signature>");
    if (!$value$plusargs("max_cycles=%d", max_cycles))
      max_cycles = 100_000_000;

    assert (address_in_memory(start_addr) && address_in_memory(done_addr))
      else $fatal(1, "marker addresses outside benchmark memory");
    assert (start_addr != done_addr)
      else $fatal(1, "start and completion addresses overlap");
    if (CompiledSpeculativeMode)
      assert (variant == "candidate")
        else $fatal(1, "speculative binary mislabeled as %s", variant);
    else
      assert (variant == "baseline")
        else $fatal(1, "resolved-history binary mislabeled as %s", variant);

    for (int unsigned byte_index = 0; byte_index < MemBytes; byte_index++)
      mem[byte_index] = '0;
    $readmemh(image_path, mem);
    trace_fd = $fopen(trace_path, "w");
    if (trace_fd == 0) $fatal(1, "cannot open trace file %s", trace_path);
`ifdef SGF_CHARACTERIZATION
    characterization_open();
`endif

    repeat (8) @(posedge clk);
    @(negedge clk);
    rst_ni = 1'b1;
  end
endmodule
