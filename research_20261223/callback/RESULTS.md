# Callback writes to late-selected destinations

[Protocol](PROTOCOL.md) · [other implementation and trace screen](../memory/wait/RESULTS.md) · [per-cell results](results.txt) · [predecessor checks](phases.txt)

A caller initializes a result, calls a function pointer, and reads the result. On this Apple M5, a large throughput loss can be reproduced independently when a comparison controls **where** the callee stores a value. It has much less effect when it controls whether the callee stores a value to a fixed slot, or when the value is returned in a register. All implementations sum the same table results, with assertions for both warmup and measurement. At 63/64 hits and unit stride, medians in ns per call are

| Callback and caller | Native O3 | O2, reordered link, stack protector off |
|---|---:|---:|
| Direct pointer, skip on miss | 0.79 | 0.79 |
| Direct pointer, always write selected value | 0.70 | 0.70 |
| Select between two pointer arguments | 9.27 | 9.32 |
| Select pointer by indexing array | 8.72 | 8.73 |
| Return value directly | 0.69 | 0.69 |

The extra store to scratch is synthetic and unobserved. [O3 disassembly](loops0.s) and [O2](loops1.s) show the expected output reloads, skipped stores under a branch, CSEL of destination or data, and indexed lookup. The runtime zero-index control can be fast, but it also changes the stack and registers. It is **unstable** on some forms. No proposed compiler rule or inference of an actual hardware structure.

The phase sweep controls the preceding callback on the same caller. With direct stack reload and two pointer arguments at 63/64 hits, preceding by an always-correct write changes 2,048-call median time from 9.34 to 6.01 ns. At 131,072 calls medians are 9.32 and 9.11. With direct stack reload and indexing into an array of pointers the long medians are 8.52 and 8.60. At 64/64 the two pointer arguments cost 9.47 ns while the array costs 0.70 in the same-prelude case. One indexed reload case has an interquartile range of 0.69–9.26 ns even for the longest trial. Core type, clock, predictor state, instruction scheduling, CSEL speculation and machine activity are not isolated. Both seeds use the same executable and host. These are paired diagnostics, not independent workload samples.

The inspected omnetpp trace case has a fixed destination when a write occurs. Its major callee alternates writes with omissions. The rare-address pattern in the table example cannot be assigned to those calls by their common dataflow shape. No material application performance claim.

To reproduce on Apple Silicon, run from a copy of the research directory to retain the original measurements. The scripts use separate translation units without link-time optimization. A 1,024-row table repeats 80 times with one of two traversal strides and a new tag mask per repetition. The compiler is recorded in [compiler.txt](compiler.txt). Daily-machine timings are unpinned.

```sh
sh callback/run.sh > callback/compiler.txt
python3 -B callback/analyze.py > callback/results.txt
sh callback/history.sh
python3 -B callback/phase.py > callback/phases.txt
```
