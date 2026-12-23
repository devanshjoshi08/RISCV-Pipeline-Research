# A placement cliff and its limits on one Apple M5

[Protocol](PROTOCOL.md) · [native two-store control](../audit/M5_WAIT_PROTOCOL.md) · [independent occurrence screen](../audit/M5_FREQ_PROTOCOL.md)

At a measured overlap fraction near 63/64, moving one 8-byte store across the last address calculation halved time per iteration **only for a short address chain**. This survives register changes, distinct addressing modes and eight entry alignments. It does not identify a speculative mechanism, and it has limited demonstrated reach.

## Checks and outcomes

- The pilot with dynamically selected operands [shows](pilot.txt) ~9.3 ns at 63/64 overlap for the five-multiply mix, even when both operands are available early. Its two additional branches and adjacent accesses change the comparison. The primary [code audit](checked.txt) checks each of the 704 linked loops against its CSV label, including entry alignment, operands and spacing. In the distance sweep all other loop operations, placement of the second store, final load and back edge agree at fixed depth and padding modulo 256 bytes. Absolute PCs differ.
- Sweep one through five multiply instructions at the two endpoints only. At 63/64 the [address sweep](address.txt) across 32 base and encoding combinations in each of two independently laid out binaries gives 10.58→5.04 and 10.50→5.00 ns (one multiply, first store moved next to second). Five multiplies give 15.11→15.39 and 15.11→15.38. At 0/64 the short chain slows from about 0.58 to 1.24 ns. At 64/64 the longer result is layout sensitive. Avoid inferring hard thresholds from these times.
- In a separate [distance sweep](distance.txt), the median of per-cell medians for 63/64 one multiply, across eight padding choices × two layouts, jumps from 5.15 to 10.54 ns on inserting just one existing instruction between the stores. At 32/64 the same comparison is 4.99→5.61 ns. These loops have an unconditional first store, one of two targets for the second store and a live result from the first address. The step changes only high bits, keeping the selector inputs and address sequence identical across implementations.
- The [source test](source.txt) uses ordinary C++ and [Apple clang 21](compiled.txt). At 63/64 the default short loop takes 6.707 ns. Explicit forwarding via a ternary (compiled to CSINC) takes 2.506 ns and wins all 23 paired repeats. With five multiplies it takes 6.961 vs 14.001 ns. At 0/64 it loses all 23 at both lengths, 2.487 vs 0.562 and 6.961 vs 0.913 ns. Moving the store in C++ yielded a different emitted order, with a live ADD between stores for the short form. The [serial build](serial.s) also adds an inner backedge to the five-multiply path. Results are for conditions on this test, with no core pinning or frequency locking. There is no comparison here to the best hand-written hash or implementation for an application.
- The application scan is thin. A late store can be followed by a reload without exposure to the microbenchmark effect. Intervening accesses and address readiness must be checked dynamically. Neither x86 address traces nor a handful of AArch64 sequences establish an incidence-weighted benefit on Apple silicon. Defer hardware proposals pending a material application case.

## Reproduce locally on Apple Silicon

Run from the research directory. The scripts below regenerate CSVs, so use a fresh copy to keep recorded measurements. Disassembly is produced in scratch. Operation order is shuffled, timing is in ns and iteration counts are per row. The ordinal order is paired by repetition with a shared initial state. Correct memory and result are checked after each timed invocation. No assertion-disabled builds.

```sh
python3 -B crossing/build.py
scratch/crossing/time 1717 16000 9 > crossing/pilot.csv
python3 -B crossing/score.py > crossing/pilot.txt
python3 -B crossing/address.py
python3 -B crossing/address_score.py > crossing/address.txt
python3 -B crossing/distance.py
python3 -B crossing/distance_score.py > crossing/distance.txt
python3 -B crossing/audit.py > crossing/checked.txt
python3 -B crossing/source.py 1741 save > crossing/compiled.txt
python3 -B crossing/cxx_score.py 1741 > crossing/source.txt
```
