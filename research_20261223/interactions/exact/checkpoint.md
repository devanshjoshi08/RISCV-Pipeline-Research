# All-source availability for direction prediction

Run from `research_20261223/interactions`. Inputs are all 28 first windows in the two CBP manifests. Hashes are checked before replay.

    python3 exact/run.py cut pilot.csv 0 compress_0_0 fp_0_0 infra_0_0 int_0_0 media_0_0 web_0_0
    python3 exact/run.py cut rest.csv 0 $(awk -F, '$3=="0" && $4 !~ /_0_0.gz/{gsub(".gz","",$4);print $4}' ../inputs/cbp{,_extra}_windows.csv)
    { cat exact/pilot.csv; tail -n+2 exact/rest.csv; } > exact/panel.csv
    python3 exact/sum.py exact/panel.csv
    python3 exact/run.py legal legal.csv 0
    python3 exact/tally.py exact/legal.csv

`run.py` uses the existing [multiple-result probe](../multi/checkpoint.md), privately compiled SHA-256 28d1b84e9f6fd9ed7aa2f7a2233e0f062924ea32535510f89689a1bf915cb916, if already built. Uses large CBP25, 192 KiB TAGE-SC-L, no overrides, CRACK=2 (fixed double SIMD width) MULTI=7 (pre-instruction inputs on split loads and SIMD plus max completion for repeated destinations). The 1024-piece window and width 16 are generous. Read event timing into memory via a private FIFO. Re-read original uncracked instructions and assert accounting matches for the 2M macro ROI after 400k warmup. Use latest completion over all pieces per macro and prefix maximum for retirement, a simplification for multiple destinations. No wrong-path register traffic. A discontinuity in control flow clears register provenance. These windows share applications and are not independent.

## Structural oracle

Count every branch for which all dynamic register inputs can be computed in time, recursively until every leaf is available, with perfect knowledge of the future correct-path instruction sequence and required register versions. Unready loads, stores and opaque control operations cannot propagate. Permit scalar ordinary ALUs, including no-input constants, without opcode checks. Limit to eight ALU levels, 32 distinct ALUs and 32 leaves. 65 is XZR and 64 is NZCV. No initial register state is assumed. Retrospective upper estimate conditional on these constraints, without timing feedback or path prediction. Charge is the simulator's baseline fetch delay on each misprediction, including possible pre-existing resource delays. It cannot be interpreted as saved cycles.

Baseline 7,075,188 conditional branches, 192,820 errors or 3.443 MPKI and 11,365,364 charge cycles. For a branch fetched at F, require each leaf at arithmetic depth d ready by F−1−d, one cycle per stage plus final test, except where noted. `phys` admits ready tags until next writer of that architectural register retires. `ret` requires already committed. `rat` requires no newer writer decoded, using F_writer+2 as a proxy for rename. `maps` permits either `rat` or `ret`. These tests allow reading a different tag at each depth. The score uses a greedy stop when ready. When a value is unavailable at that cut the oracle can recompute it from earlier sources. `pre` starts at F−8, `late` at F+1, `decode` requires all recomputed instructions already decoded in time. `phys0` sets every deadline to F−1. `raw` additionally permits all ready history even if stale. `all` expands that union to slow integer, FP and call-link writers.

| Mode | Covered errors per thousand | Fraction of charge |
|---|---:|---:|
| all | 0.341 | 2.13% |
| raw, phys0 | 0.334 | 2.07% |
| phys | 0.259 | 1.59% |
| ret | 0.191 | 1.17% |
| rat | 0.231 | 1.41% |
| maps | 0.245 | 1.50% |
| pre | 0.199 | 1.22% |
| decode | 0.029 | 0.16% |
| late | 0.295 | 1.82% |

Of 14,526 phys errors, 1,551 need no arithmetic, 4,845 need depth one, and 8,130 need at least two levels. 6,660 occur within 16 macros after another redirect of any kind. Requiring at most two leaves and four ALUs, all recomputed nodes among the previous 16 macros in the same basic block, leaves 8,219 errors, only 0.039 MPKI of them at depth two or greater. In CSV depth 9 signifies ineligible. Per-depth totals use a dynamic rather than static slice shape, which can vary at the same PC. The latency reduction available beyond the ordinary compare is small.

## Semantic witness

AArch64 opcodes are missing. For each branch PC enumerate CBZ/CBNZ on W/X and TBZ/TBNZ on its recorded GPR or 14 standard B.cond conditions on NZCV. For adjacent flag-only producers with one or two scalar sources, enumerate CMP/CMN W/X on registers or immediate 0..31, with reversed subtraction. Train only the first 300k, require ≥32 samples and ≥2 in each direction, and assert all training outputs complete before the first scored fetch. Require exact full NZCV throughout training for compare candidates and unanimity on the predicted test at use. Every case here assumes exact register identification and early access to the code slice. No PC capacity, bandwidth or lookup delay. `ready=0` denotes the all-events diagnostic with perfect timing, `ready=1` requires input by F−1 or both compare sources by F−2 if flags unavailable. Cases in the latter are disjoint across labels 0 GPR, 1 flags, 2 comparison.

| Input | Eligible errors before warm fit | Unanimous attempts | Would fix | Newly wrong |
|---|---:|---:|---:|---:|
| Ready GPR | 1,319 | 14,383 | 170 | 0 |
| Ready NZCV | 232 | 419 | 42 | 0 |
| Adjacent comparison | 2,265 | 11,715 | 947 | 0 |

1,159 total fixes (0.0207 MPKI) with 571 on int_4_0. Removing the timing restriction produces 10 wrong comparison outcomes on 1,308,919 unanimous attempts. 22 have at least one surviving compare hypothesis inconsistent with recorded NZCV. No claim of soundness for the inferred encodings or calibrated improvement. Sparse observed samples and restrictive instruction families explain part of the large drop from the structural estimate. An actual instruction encoder could know the operation without profiling.

[Arm deterministic sample propagation](https://patents.google.com/patent/US12596552B2/en) already describes deterministic memory-free slices through register values. [Another Arm filing](https://patents.google.com/patent/US20250245012A1/en) includes sampling at redirection. Also [Branch Runahead](https://hps.ece.utexas.edu/pub/PruettPatt_BranchRunahead.pdf) and [Slipstream](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/paper_HPCA-31_Phelps.pdf). See [one-ready-operand controls](../../rank/SCREEN.md) and [earlier value and address screens](../../branches/checkpoints.md). No new mechanism established by this bound.

## Earlier branches on the same pending operand

    python3 exact/run.py path related.csv 0 compress_0_0 fp_0_0 infra_0_0 int_0_0 media_0_0 web_0_0 int_1_0 int_4_0 compress_3_0 infra_6_0
    python3 exact/run.py path challenge.csv 0 infra_0_0 int_4_0 infra_6_0 int_2_0 infra_1_0 infra_2_0 media_1_0 web_1_0 web_4_0 compress_1_0
    python3 exact/relations.py exact/related.csv exact/challenge.csv

Original related.csv predates the three extra late-availability rows. Regeneration includes them. The two selections overlap on three deliberately reused samples. Use them separately.

Suppose an earlier control in the last 256 macros tested x against y, and the current tests x against z. If x is still pending but y and z are available and their order implies the new condition under the earlier *predicted* direction, redirecting the new prediction is plausible. This is conditional on the program reaching the current branch. Test generous dynamic necessary conditions only. Give perfect knowledge of register tags and input identities. Track direct GPR inputs and flag producers with one or two integer arguments, allowing any scalar ALU even if not a comparison. Single-register cases use a dummy constant, which need not equal any other such constant. No relation is proven. Ignore operand identity proofs through copies and expressions.

On the first 20M measured macros, 8,334 of 93,017 mispredictions share a pending input. Requiring every nonshared input ready before fetch retains 1,685. Only 348 have distinct dynamic input sets, 132 with two real nonzero register IDs in each. Merely 31 have distinct input sets and an earlier test fetched two cycles earlier. The follow-up panel retains 367 and 103, with 32 spaced cases. Even if later resolution is acceptable and all PC pairings and predicates work perfectly, 1,083 two-real-input errors have nonshared arguments ready by the time of the last needed compare less two cycles, allowing for F+3 decoding. Only 241 can save ≥10 cycles. Total modeled remaining delay 0.61% of baseline misprediction charge on this follow-up panel. No further investment in this pattern. In the CSV, late, late10 and lead cost fields sum the optimistic remaining delay rather than total charge.
