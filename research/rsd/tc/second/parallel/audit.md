# Independent review of the parallel update

**Judgment.** The contribution candidate is a bounded recovery and short-history readout for the *same* encoded checkpoint. It substantially reduces the cost of a straightforward serial implementation. Evidence for improved processor throughput remains weak. Speculative history repair is established in [US6189091B1](https://patents.google.com/patent/US6189091B1/en). [XiangShan's BPU design](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/frontend/BPU/) already maintains folded histories ahead of TAGE lookup. The [earlier review](../../theory/prior.md) identifies precedents for repetition counters and compressed branch histories. These comparisons support a narrow implementation claim. They do not establish priority for the combination.

## Logic and proof boundaries

I compared [control](control.svh) to the [original SoomRV control](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L207-L248) and the extracted reference. The three-bit action field makes the write and append cases mutually exclusive. Recovery can restore one earlier prediction and add one correction. Recovery preempts ordinary advance. Training restores at most one earlier prediction and retains the additional regular-branch gate. All offsets are three bits in this configuration.

For a full 32-bit prefix after s appends, [look](look.svh) finds the first original period mismatch n between 30 and 62, defaulting to 63. Earlier mismatches would still appear in the literal 32-bit word for s ≤ 2. If the original state is literal, the short countdown is 159−n−s, including a transition through length 64. In an encoded state it is max(age−32−s, 0). Bit 63 is a marker and cannot extend the literal scan. The bound matters. For an original word containing only bit 29 and three appended zeros, the true mismatch is now at 32, giving 127. Extending this circuit to s=3 would give 115 because it first detects position 41.

I inspected all six [build](build.py) proofs for raw, long and joint at RTL and after mapping. Each compares the updated 64-bit word and both 85-bit key vectors, with no input constraints or ignored golden X values. The 210 input bits are arbitrary binary values. No mapped cell pin used a constant, X or Z. Library latch and reset warnings concern unused cell definitions. All instantiated cells are combinational. This establishes interface equivalence to the extracted reference, subject to the extraction and cell models. It excludes four-state behavior, memory and clock integration. Mode 3, the separate local control, is outside these proofs. Reusing the joint lookahead without forcing its local marker would fail even with all-zero history and no advance.

The [two-append proof](proof.md) checks the full long word. To rule out differences hidden by the key hashes, I also compared **all 32 short bits** at all three legal offsets in one SAT query. It passed with 5,871 variables and 16,482 clauses in Yosys 0.72. Replay from `tc/second` with the following command.

```sh
"${YOSYS:-yowasp-yosys}" -Q -s - <<'YS'
read_verilog -sv <<EOS
module lookcheck(input logic [63:0] h, input logic a,b, output logic bad);
`include "encoding/append.svh"
`include "encoding/project.svh"
`include "parallel/look.svh"
wire [63:0] q1=tc_step64(h,a,1'b1);
wire [63:0] q2=tc_step64(q1,b,1'b1);
assign bad=(tc_look(h,h[31:0],0)!=tc_project32(h)) ||
    (tc_look(h,{h[30:0],a},1)!=tc_project32(q1)) ||
    (tc_look(h,{h[29:0],a,b},2)!=tc_project32(q2));
endmodule
EOS
prep -top lookcheck -flatten
opt -full
sat -verify -prove bad 0 -show-inputs
YS
```

## Cost and the hardware comparison

I recomputed areas from mapped cell counts and LEF dimensions and checked ABC logs against the [conventional maps](../encoding/cost.csv). Each cell below gives the conventional result followed by the parallel result.

| Mode | Cells | Area in µm² | ABC delay in ps | Maximum grouped delay in ps |
|---|---:|---:|---:|---:|
| Raw | 1,026 → 814 | 1,706.124 → 1,364.314 | 557.27 → 602.24 | 606.29 → 650.35 |
| Long | 1,850 → 1,304 | 2,429.112 → 1,905.890 | 1,326.58 → 717.41 | 1,368.09 → 756.94 |
| Joint | 2,204 → 2,009 | 2,921.478 → 2,626.750 | 1,618.02 → 834.11 | 1,681.90 → 904.50 |

Joint cuts ABC delay 48.45% versus serial joint but still adds 38.50% delay and 92.53% area versus factored raw. Raw itself becomes slower with factoring. These are comparable pre-layout logic cones. Neither timing method includes the table read, consumer selection, interconnect or full pipeline slack.

The [loop comparator](../loop/trip.sv) spends 96×36 table bits, 32×17 pending bits, two replacement bits and two registered vote bits. [Backup metadata](../loop/patch.py) adds 64 bits. Total 4,068 fits the 4,096 released array bits with 28 spare, even before counting two narrower base control registers. Every run reached first retirement at cycle 4,113. This matches a logical storage ceiling. The [loop lookup](../loopcheck/extract.py) alone maps to 7,271 cells, 7,872.536 µm² and 2,721.51 ps with all entry bits as inputs. This implementation exposes the queue search and array selection. Its boundary differs from the history-to-key cone. Neither value can be converted directly to a processor frequency or added to the other.

## Does joint improve on dedicated loops?

I checked 450 archived [ordinary](../core/sim.tar.xz) and [loop](../loop/trips.tar.xz) observations against their result rows and verified identical per-program retired PC counts and taken counts. Changes below use the geometric mean of paired cycle ratios minus one and the sum of direction error differences. Lower is better.

| Candidate / reference | All 45 cycles | Errors | Cycles without duff and cover | Errors without both |
|---|---:|---:|---:|---:|
| Joint / raw | −0.2030% | −1,420 | −0.0478% | −111 |
| Exit / raw | −0.5041% | −5,582 | −0.3648% | −4,283 |
| Joint / exit | +0.3026% | +4,162 | +0.3182% | +4,172 |

Exit alone reduces errors at cover PC 5860 from 697 to 16 and duff PC 6164 from 632 to 14. Joint gives 12 and 10. The small extra improvements at those sites do not generalize. Adding joint to exit costs 492 errors and 0.0012% cycles overall. Adding it to body-plus-exit saves 1,048 errors and 0.0587% cycles, reversing to 526 extra errors and 0.0569% more cycles when sudoku is omitted. These omissions are retrospective sensitivity checks. The data support neither reliable complementarity nor overall superiority at equal clock. The comparison concerns the archived trip policy, including its pending-record handling. A guarded replacement needs its own scores.
