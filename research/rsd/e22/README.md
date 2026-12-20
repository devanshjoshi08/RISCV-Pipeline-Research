# E22 · Rejected ten-bit proposal

[Design and mode numbers](DESIGN.md) · [Independent audit](../audit/e22.md) · [All comparisons](../audit/e22_raw.txt) · [Raw logs](records.tar.xz)

Replacing the older six bits after a uniform four-bit suffix helped the initial 11 programs (−1.69% geometric-mean cycles) and hurt the next seven (+0.97%). Compared with 30 raw bits the latter slowdown reached 5.19%. A matmult-int ranking depended on whether memory dependency entry 454 trained. Two explicit interventions changed its execution by about 163,000 cycles. No conclusion about the quality of a predictor follows from that single speedup. Keep this experiment as a negative control.

The exposed defect is that a four-bit suffix throws away useful information. Once a run ends, its count can also remain in the lookup history. [E23](../e23/DESIGN.md) bounds that loss and restores raw history on exit. All E22 jobs use a pinned RSD test harness. The 30-bit mode has a separate history budget. The processor model exposes full-width signals for convenience even for ten-bit cases.
