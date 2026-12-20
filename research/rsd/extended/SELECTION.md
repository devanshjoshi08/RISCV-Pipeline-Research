# Extended workload selection

Frozen before cross-compilation or simulation of these candidates, 2026-12-20.
Sources are the integer subset listed below from [BEEBS](https://github.com/mageec/beebs/tree/049ded9f3aeb5591f553879d3a0376b8614e9422/src).
The archive is pinned in prepare.py. Selection uses source-level workload diversity,
a positive upstream verifier and a freestanding footprint likely to fit RSD.
This is a purposeful sample. No predictor results enter selection.

| Program | Upstream source under src/ | Reason | Fault before verification |
| --- | --- | --- | --- |
| dijkstra | dijkstra/dijkstra_small.c | Queue-based graph traversal, 100 distances | output[0] |
| levenshtein | levenshtein/liblevenshtein.c | Edit-distance dynamic programming | return value |
| fdct | fdct/libfdct.c | Integer 8 × 8 signal transform | block[0] |
| aha-compress | aha-compress/compress_test.c | Four integer masked bit-packing routines | returned error flag |
| strstr | strstr/libstrstr.c | Substring search | return value |
| tarai | tarai/libtarai.c | Recursive calls and returns | return value |
| cnt | cnt/cnt.c | Matrix generation, classification and reduction | return value |

Build all seven in order. Log failures, preserve the inputs and upstream verification
logic, correct only integration problems, and do not substitute another program.
Use a noinline wrapper around separate initializer and kernel calls, verify the last
result once, and independently invert one low bit immediately after the wrapper returns.
Retain all programs passing full emulation and the negative test. Keep any later RTL
mismatch visible and treat that case as unvalidated.

Calibrate from a single software-emulated iteration only. Divide 350,000 by the
one-iteration wrapper's instruction count, rounding to nearest integer, minimum one.
The longer profile uses four times the baseline repetitions. Keep code placement
fixed apart from explicitly requested relocation experiments. Repeating deterministic
inputs tests duration, not input diversity. Separate follow-up input pairs may use
new datasets and separately verified answers, with explicit provenance.
