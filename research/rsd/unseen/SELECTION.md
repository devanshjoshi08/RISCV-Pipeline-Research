# New E23 workload selection

Selected by static inspection on 20 December 2026 before cross-compilation, calibration or simulation. The [E23 design](../e23/DESIGN.md) is frozen at 30 history bits, k = 22, p = 2. This batch excludes all [five original](../workloads/reference.csv), [six holdout](../holdout/SELECTION.md) and [seven subsequent](../extended/SELECTION.md) programs and their variants. Use one default unpadded image per new program. No predictor results enter selection.

| Kernel | Upstream source | Reason | Bit flipped after execution |
|---|---|---|---|
| bubblesort | BEEBS bubblesort/libbubblesort.c | Adjacent swaps on descending integers | Array[0] |
| ctl-stack | BEEBS ctl/ctl.c with CTL_STACK | Stack allocation, push and pop over integers and pairs | a0 |
| cover | BEEBS cover/libcover.c | Switch statements of three sizes, potentially optimized by GCC | a0 |
| duff | BEEBS duff/libduff.c | Duff's device, byte copying | source[0], the upstream destination |
| expint | BEEBS expint/libexpint.c | Nested loops with integer division and a special case | a0 |
| recursion | BEEBS recursion/librecursion.c | Recursive Fibonacci evaluation | a0 |
| stringsearch1 | BEEBS stringsearch1, all three source files | Forward and reverse pattern matching | a0 |
| qrduino | Embench qrduino, full encoder and frame construction | QR frame construction and packed bit operations | strinbuf[0] |

Use the pinned [BEEBS](https://github.com/mageec/beebs/tree/049ded9f3aeb5591f553879d3a0376b8614e9422/src) and [Embench](https://github.com/embench/embench-iot/tree/09c2ed8c3b7008c95d08b038de4a3f6dc103ed70/src) archives from the previous validations. Require an upstream answer check for every program. Use unchanged inputs and kernels. Call the encoder with one local iteration per invocation, as in the Embench holdout. The wrapper calls the initializer followed by the kernel at each repetition. Check the last result once. Repeat in a fresh emulator with one low bit flipped on return from the wrapper, before the verifier.

Round 400,000 divided by the instruction count of one emulated wrapper invocation to the nearest integer, minimum one. Retain the result even if the single invocation is long or a compiler simplifies the code. Record failures and resolve integration issues only. No substitutions or exclusions based on performance. Preserve all final register values, digest each image and compare with the stock RSD core before handoff. This cohort evaluates transfer across programs within two embedded benchmark suites.
