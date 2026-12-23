# Independent third-reader handoff screen

Apple M5 on macOS, 23 Dec 2026. The signed metric is the median paired difference in ns per completed request after an observer pulse at ACK+8 versus ACK+64. Same op, lag, layout seed and randomized trial, 72 pairs across seeds 418779, 928331 and 114507, early lags 0, 5 and 10 MUL. Observer coverage median 1.0. The four sequence words occupy different 16 KiB pages. The observer only reads the gate and immutable neighbor or issues a hint to the neighbor. It sends no completion. Three threads each time-window, 256 warm and 1024 measured. No per-round clock. See PLAN.md and pretrial.sha256 for the primary M160 design. 

|216 ADD writer, LDR observer|Immediate|M160 delayed|A480 delayed|
|---|---:|---:|---:|
|Poll ACK|+0.59|+3.64|+2.63|
|Poll separate DONE only|+32.12|+43.11|+44.05|
|Poll DONE then acquire ACK once|+30.78|+46.37|+52.61|
|Late writer address, DONE only|+30.31|+42.95|+42.81|
|Late writer address, DONE then ACK|−0.22|+0.20|+0.08|

Immediate reported from M160 binary only. L1 prefetch broadly mimics LDR, L2 and NOP near zero on DONE then ACK. Store hint on +8 helps immediate direct ACK by 22.2 ns, hurts immediate DONE then ACK by 30.7 ns. Caution, timing and operation interact. At late lags of 48/64/80 observer MULs, the immediate DONE then ACK LDR contrast reverses to −16.5 ns. +128 as control and stable endpoint CPU tags generally confirm early signs on the large contrasts. Tag filtering checks whether the low 20 TPIDR_EL0 bits match before and after each case for all threads and bits 12 through 19 read 1. These endpoints do not establish affinity. 

The DONE-only signal survives a late store address when an otherwise writer-private ACK can acquire a new sharer. DONE then one ACK read preserves the signal only with early writer address. Absolute A480 immediate medians at +64 and +8 are 187.0→219.8 ns with early address and 218.3→218.5 ns with late address. The observer removes an early-address benefit. Forcing a late address itself offers no proven advantage here. The single post-read can issue speculatively before DONE. No coherence mechanism, ownership state or instruction issue order is inferred. 

The original independent direct-ACK claim largely failed. Even with A480 and 240 writer ADDs, Δ=+3.85 ns [2.6,5.1] IQR, median first-hit fraction 0.50 at either offset. Inspect pulse.s, function reader<1>. Clang compares observed x10 to expected x8, then carries x8 to the next round. It has optimized away the loop-carried data dependency on the returned value, despite the C++ spelling last=now. This differs from the comparison in ../../hinge/third.cc.

## Reproduction

Build using clang++ -std=c++20 -O3 -mcpu=native -Wall -Wextra -Werror SOURCE.cc -o SOURCE, substitute pulse, add and cadence. Optionally append -S and use SOURCE.s as the output to inspect. Use python3 -B run.py, runadds.py, runcadence.py respectively in independent fresh output directories. Run score.py and scoreadds.py with no argument for all rows or stable for endpoint filters. Save output as table.csv and a.csv, use view.py on each. Commands assume scripts and generated binaries are copied together. A480 delayed changes only the requester first-poll chain from 160 MULs to 480 ADDs. It is a diagnostic after the weak first result.

## Matched dependence control

A direct challenger recovers much of the loss. See CADENCE.md and cadence.sha256. Generate code with python3 -B cadence.py. Score runcadence.py outputs using scorecadence.py or scorecadence.py stable, then brief.py to obtain c.txt and cstable.txt. Arithmetic, returned-value checksum and opaque polling loop were held in 7 and 19. In cadence.s reader 7 loads x27 then moves it to x26 to seed the next request. Reader 19 loads x10 and uses it for the checksum only, moving expected x8 to x26.

|Writer and direct reader|LDR paired ns [IQR]|+64, +8 first success|
|---|---:|---:|
|240 ADD, actual reply 7|21.08 [17.83,35.82]|1.00, .42|
|240 ADD, expected sequence 19|1.53 [−1.87,3.05]|.75, .75|
|216 ADD, actual reply 7|21.24 [10.93,31.92]|1.00, .73|
|216 ADD, expected sequence 19|0.35 [−1.30,1.87]|.66, .75|
|216 ADD late address, actual reply 7|1.10 [−2.76,4.55]|0, 0|

36 pairs each, matched early LDR lags. NOP and L2 contrasts at most 0.35 ns in magnitude for these five cells. Filtered by stable endpoint tags, 240 ADD 7 and 19 retain 20.96 and 1.59 ns respectively. An extra control 11 makes the single ACK address dependent on the returned DONE value via two XORs. With 216 ADDs +33.83 [27.86,39.63] ns early writer and +0.71 [−4.28,10.52] late. Delaying the direct reader and preserving a response dependency matter. The third-reader effect does not require repeated ACK polling. Magnitudes vary across protocol and code generation. No evidence here quantifies production impact.
