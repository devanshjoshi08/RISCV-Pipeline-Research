# Does the controlled pattern survive the pipeline?

[Design](PLAN.md) · [12 complete cases](results.csv) · [Independent retirement checks](../referee/calibration.csv) · [Per-offset witnesses](../referee/witnesses.txt)

An RV32IM assembly loop uses arithmetic to produce a direction sequence at a single conditional PC, 0x103c, plus an indirect jump to keep going or finish. No data-dependent branch computes the sequence length. A fall-through checksum is tested at the end. Runs include all 48 episodes. The first generator draft varied the width of a load-immediate pseudo-instruction for a short case. The constant-PC check rejected the batch before simulation. Two explicit instructions now load the count in every case. The clean and perturbed images were independently rebuilt and checked.

At length 119, periods 3, 4 and 6 each take about 1.7–2.0% fewer cycles under P12 than raw. They also improve versus cl30. Period 5 gives no benefit. Period 12 itself regresses from 63 to 318 errors, adding 5,201 cycles. The [referee check](../referee/README.md) finds opposing labels with equal longest-bank keys across different phases, even though the same-phase comparison is unambiguous. Over all 12 tests, raw has 530 misses on episode ends and 115 inside episodes. P12 has 262 and 407. **Preventing 268 exit errors coincides with adding 292 other errors.** There is no suite-wide accuracy win here.

In the wiring-only repair, the two constant length 93 and 156 cases fall from 53 to 8 misses. The length-12 pattern still suffers 278 misses. The full 12-case [paired result](../parity/paired.csv) now saves 150 errors relative to raw with the same wiring. Those engineered cases demonstrate the mechanism. The [application scan](../natural/README.md) limits the transfer claim.

The 60 primary and 24 SystemVerilog replay jobs are in the two corresponding .tar.xz files. The extra 24 jobs using the modified fold are in [the wiring directory](../parity/). Only ct30 and ct38 with original wiring have per-event RTL logs. The other jobs use the C++ direction table and the same RSD pipeline. [Checker](verify_core.py) validates full registers, counters, hashes and all available event streams.
