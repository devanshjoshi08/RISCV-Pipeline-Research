// Passive per-control-event trace dumper for the continuation limit study.
// Included inside limit_trace_tb (a copy of tb/sgf_evaluation_tb.sv).  It reads
// DUT state at posedge (pre-NBA values) and never drives anything.
//
// One line per control instruction that reaches EX2 (correct path only):
//   kind pcyc rcyc if2cyc shifts pc taken pred btb spec comm ckpt ninstr mis
// kind   0=conditional branch, 1=JAL, 2=JALR
// pcyc   cycle in which the instruction left the prediction stage (IF / IF2)
// rcyc   cycle in which it was in EX2 (resolution / predictor update edge)
// if2cyc cycles it spent in the prediction stage (>1 means it was held by a stall)
// shifts number of cycles in which the SGF spec_ghr shift condition was true for it
// spec/comm  speculative / committed GHR seen at the final prediction-stage cycle
//            (baseline A: both = ghr)
// ckpt   PHT training history seen at EX2 (SGF tops: carried checkpoint; A: live ghr)
// ninstr number of real (non-bubble) instructions that passed EX2 before this one
// mis    ex2_mispredict (conditional branches only)
`ifdef LT_SIX_STAGE
  wire [31:0] lt_pred_instr = dut.if_instr;
`else
  wire [31:0] lt_pred_instr = dut.if2_instr;
`endif
`ifdef LT_BASELINE
  wire [5:0] lt_spec = dut.u_bp.ghr;
  wire [5:0] lt_comm = dut.u_bp.ghr;
  wire [5:0] lt_ckpt = dut.u_bp.ghr;
`else
  wire [5:0] lt_spec = dut.u_bp.spec_ghr;
  wire [5:0] lt_comm = dut.u_bp.committed_ghr;
  wire [5:0] lt_ckpt = dut.ex2_ghr_checkpoint;
`endif
  wire lt_shift_now = dut.u_bp.btb_hit &&
                      (dut.u_bp.btb_type[dut.u_bp.btb_predict_idx] == pkg_riscv::BTB_BRANCH) &&
                      !dut.u_bp.flush;
  wire [1:0] lt_kind_now = (lt_pred_instr[6:0] == 7'b1100011) ? 2'd0 :
                           (lt_pred_instr[6:0] == 7'b1101111) ? 2'd1 : 2'd2;
  wire lt_ctrl_now = (lt_pred_instr[6:0] == 7'b1100011) ||
                     (lt_pred_instr[6:0] == 7'b1101111) ||
                     (lt_pred_instr[6:0] == 7'b1100111);

  typedef struct packed {
    logic valid;
    logic [1:0] kind;
    logic [31:0] pc;
    logic pred, btb;
    logic [5:0] spec, comm;
    logic [31:0] pcyc;
    logic [15:0] if2cyc, shifts;
  } lt_meta_t;
  lt_meta_t lt_id, lt_ex1, lt_ex2;
  integer lt_fd;
  string lt_path;
  longint unsigned lt_cycle, lt_ninstr;
  integer lt_if2cyc, lt_shifts;
  longint unsigned lt_orphan_shifts;

  initial begin
    if (!$value$plusargs("TRACE=%s", lt_path)) lt_path = "trace.txt";
    lt_fd = $fopen(lt_path, "w");
  end

  always @(posedge clk) begin
    if (!rst_n) begin
      lt_id <= '0; lt_ex1 <= '0; lt_ex2 <= '0;
      lt_cycle = 0; lt_ninstr = 0; lt_if2cyc = 0; lt_shifts = 0;
      lt_orphan_shifts = 0;
    end else begin
      lt_cycle = lt_cycle + 1;
      // ---- EX2: resolution events ----
      if (dut.ex2_branch || dut.ex2_jal || dut.ex2_jalr) begin
        if (!lt_ex2.valid || lt_ex2.pc != dut.ex2_pc)
          $fatal(1, "LT_ERROR control metadata mismatch at EX2 pc=%h", dut.ex2_pc);
        $fwrite(lt_fd, "%0d %0d %0d %0d %0d %h %0d %0d %0d %0d %0d %0d %0d %0d\n",
          lt_ex2.kind, lt_ex2.pcyc, lt_cycle, lt_ex2.if2cyc, lt_ex2.shifts, lt_ex2.pc,
          dut.ex2_branch ? dut.ex2_branch_taken : 1'b1, lt_ex2.pred, lt_ex2.btb,
          lt_ex2.spec, lt_ex2.comm, lt_ckpt, lt_ninstr,
          dut.ex2_branch ? (dut.ex2_branch_taken != dut.ex2_predicted_taken) : 1'b0);
      end
      // CSR accesses (kind 3, csr address in the pc field) delimit the program's
      // measured region; the analysis uses them to select the counted window.
      if (dut.ex2_csr_op != pkg_riscv::CSR_NONE && !dut.mdu_stall && dut.ex2_pc != 32'b0)
        $fwrite(lt_fd, "3 0 %0d 0 0 %h 0 0 0 0 0 0 %0d 0\n", lt_cycle, dut.ex2_csr_addr, lt_ninstr);
      if (!dut.mdu_stall && dut.ex2_pc != 32'b0) lt_ninstr = lt_ninstr + 1;

      // ---- pipeline metadata, same precedence as the characterization monitor ----
      if (dut.ex1_ex2_flush) lt_ex2 <= '0;
      else if (!dut.mdu_stall) lt_ex2 <= lt_ex1;
      if (dut.id_ex1_flush) lt_ex1 <= '0;
      else if (!dut.id_ex1_stall) lt_ex1 <= lt_id;

      lt_if2cyc = lt_if2cyc + 1;
      if (lt_shift_now) lt_shifts = lt_shifts + 1;
      if (dut.if_id_flush) lt_id <= '0;
      else if (!dut.if_id_stall) begin
        lt_id.valid <= lt_ctrl_now;
        lt_id.kind <= lt_kind_now;
        lt_id.pc <= dut.u_bp.pc_if;
        lt_id.pred <= dut.u_bp.predict_taken && dut.u_bp.predict_valid;
        lt_id.btb <= dut.u_bp.btb_hit;
        lt_id.spec <= lt_spec;
        lt_id.comm <= lt_comm;
        lt_id.pcyc <= lt_cycle[31:0];
        lt_id.if2cyc <= lt_if2cyc[15:0];
        lt_id.shifts <= lt_shifts[15:0];
        if (!lt_ctrl_now) lt_orphan_shifts = lt_orphan_shifts + lt_shifts;
      end
      if (dut.if_id_flush || !dut.if_id_stall) begin
        lt_if2cyc = 0; lt_shifts = 0;
      end
    end
  end

  task lt_close;
    $display("LT_TOTAL cycles=%0d ex2_instructions=%0d orphan_shifts=%0d",
             lt_cycle, lt_ninstr, lt_orphan_shifts);
    $fclose(lt_fd);
  endtask
