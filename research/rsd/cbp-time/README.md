# E23 in CBP 2025

This timing check reuses [the six development windows](../external/reader.md) with the [frozen E23 settings](../e23/FREEZE.md). It tests sensitivity to a second execution model. The inputs informed the original selection, so they cannot establish generalization.

## Interface and timing

The [pinned public simulator](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0) runs its default configuration with 400,000-instruction epochs. [interface.patch](interface.patch) replaces the sample conditional predictor with [clocked.hpp](clocked.hpp). The upstream interface declarations and simulator library are unchanged. The ARM copyright and license for the patched interface appear in [NOTICE](NOTICE). No third-party traces or binaries are stored here.

* Each conditional lookup uses the low 32 bits of the byte PC, the pre-branch register and the original 4,096-bit [CompactTage](../compact/README.md). Modes 30, 31 and 32 select Phase(30,22,2,policy) with policy 0, 1 and 3 respectively, starting from zero. Their separate histories all use 30 bits. The supplied large predictor is disabled. Checkpoints and instrumentation are outside the table budget.
* [bp.cc](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/bp.cc#L76-L119) defines a conditional as taken when the next PC differs from PC + 4. The model advances only on conditional spec_update, using its supplied actual direction. The trace follows the correct path and a wrong guess stalls subsequent fetch until resolution. The default indirect predictor is perfect. No wrong-path branch stream or history rollback is simulated.
* Saved histories are keyed by the unique micro-op sequence number. The adapter checks PC, piece, prediction and outcome at execute. Training occurs only at notify_instr_execute_resolve in the simulator's callback order. CompactTage reselects the provider from current tables using that saved key. Decoding and committing do not train. [uarchsim.cc](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L385-L440) processes execution callbacks before new lookups on a newly entered cycle. Multiple predictions can also occur sequentially within a cycle. There is no modeled predictor access delay, checkpoint cost or update port limit.
* The first 400,000 architectural instructions warm up the predictor and core. Subtract the first epoch from each full counter, leaving 2,000,000 instructions per input. [Epoch boundaries](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L811-L846) use the final instruction's fetch cycle. Retain the zero-instruction endpoint epoch, which brings cycles to the latest scheduled completion. The [driver](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/cbp.cc#L296-L327) stops issuing callbacks at input EOF. Pending final updates cannot change any measured prediction. The results retain those counts, with no manufactured callbacks.
* The chip model represents a 1,024-entry window, 16-wide fetch with taken-branch stops, ten-cycle pipeline fill, caches, stride prefetching and oracle memory disambiguation. Cycles are model-specific. The CBP wrong-path-cycle counter counts fetch penalties, with no simulation of wrong-path accesses. The test uses the public timing model outside championship scoring.

## Reproduction

Use a clean working directory, Python 3.11 or newer, C++17, Git, make and zlib on a little-endian host. The recorded build used Apple clang 21.0.0 on arm64 macOS and Python 3.15.3. The original simulator prints compiler warnings for 64-bit format specifiers on this host. Epoch counts and aggregate totals are checked against each other and all conditional records. Use a checkout at the [pinned revision](../external/reader.md), the six archive prefixes, and the corresponding branch files produced there. From this directory run

```sh
work=$(mktemp -d /tmp/rsd-cbptime.XXXXXXXX)
bash build.sh /tmp/rsd-e18/cbp "$work"
python3 -B windows.py /tmp/rsd-e18/cbpdata "$work/windows" > "$work/windows.csv"
python3 -B run.py "$work"
python3 -B verify.py "$work" /tmp/rsd-e18/cbp-traces > "$work/results.csv"
python3 -B report.py "$work/results.csv"
cmp windows.csv "$work/windows.csv"
cmp results.csv "$work/results.csv"
```

Each job records its invocation, combined output and per-prediction binary records under the scratch directory. The command uses E23_POLICY set to 0, 1 or 3, the same executable and the same complete gzip input per trace. The extractor verifies the record bytes before recompression and after a complete gzip round trip. Compressed file hashes can depend on zlib version. Log hashes can depend on platform-specific formatting. Compare decoded hashes, prediction hashes and integer results when reproducing on another host.

[verify.py](verify.py) checks all conditional PCs and outcomes against the independently extracted branch streams. It reconstructs each encoded history from raw outcomes and run length, verifies per-epoch predictions and mistakes and compares key-exposure counts with the serial screen. The prediction file uses little-endian 32-bit byte PC, 32-bit history and a flag byte with outcome in bit zero and prediction in bit one. The aggregate delay, peak, pending and ordering fields describe the full 2.4 million instructions. Reversals count adjacent execute callbacks with decreasing sequence numbers. Same-cycle-after-write counts predictions with at least one earlier execute callback for a conditional in that cycle.

## Observed results

The [measured counts](results.csv) cover 1,453,165 conditional branches per policy. See [summary.txt](summary.txt) for paired cycle ratios, individual counts and leave-one-out ranges. Run `python3 -B report.py` to regenerate it. The [compressed JSON archive](logs.json.xz) maps each group and policy number, joined by an underscore, to the complete simulator log. The clean patch build reproduced the same executable byte for byte. A second integer raw-30 execution reproduced the original log and prediction stream byte for byte.

Phase made 331 fewer errors than raw and 634 fewer than no age. It improved cycle counts on two of six windows against raw and three against no age. Against raw, the geometric mean was −0.1062% with all six and +0.1112% without web. The web window contributed 280 of 331 net fewer errors and 15,335 cycles saved, exceeding the 10,841 summed cycles saved overall. Its peak of 512 unresolved conditional predictions and maximum observed callback delays above 43,000 cycles are also unusual. No other input exceeded 108 pending predictions or 900 cycles of delay.

Phase made fewer errors than no age on all six windows. Their histories differed on 85,260 measured branches. Only 278 of 634 net fewer errors occurred on those branches. The others occurred when the encodings agreed, where different prior training and execution schedules could still affect predictions. This partition describes outcomes along two separate simulations. It does not isolate the causal contribution of an individual lookup.
