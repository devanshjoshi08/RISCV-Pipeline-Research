# E23 history invariant at 30 bits

The checked parameter tuple is width 30, suffix 22, period two and saturating policy 1. A history is the sequence of outcomes **presented to the updater**, newest at bit zero. Initial state zero corresponds to an infinite prefix of zeros. These statements apply to any supplied sequence, including a speculative path. Correct checkpoint selection and which branches reach the updater are separate pipeline properties.

## Statement

Let R repeat the last two true bits to length 30. Let L be the maximum length of a suffix with period two, capped at 157. Constant runs count as periodic. The mathematical encoder E uses the last 157 outcomes.

| L | Code |
|---|---|
| 2–21 | Last 30 true bits |
| 22–29 | Last 29 true bits with bit 29 set to the complement of R[29] |
| 30–157 | R xor ((157 − L) shifted left 22) |

For every history H and binary outcome y, the actual RTL update of E(H) equals E(H followed by y). E(all zeros) is zero. Induction therefore covers arbitrary sequence lengths.

To decode the last 29, test whether bits 0–21 match R and bit 29 equals R[29]. If so, return R[28:0]. Otherwise return the stored low 29. Appending y reconstructs a full **raw 30-bit intermediate**. If the new low 22 no longer repeat, the resulting stored state is exactly that intermediate. In a long run, the xor field counts down from 127 on the thirtieth outcome to zero at 157 and stays zero. The first 30 input outcomes after reset may include implied leading zeros.

## State budget

For a fixed one of four periodic 22-bit suffixes, there are 256 possible upper-byte codes. Of 128 possible raw 29-bit suffixes, 127 already fail period two before reaching 29. The remaining suffix must distinguish L = 29, 30, …, 156 and 157+, or 129 possibilities. All are realizable by prepending a mismatch at the chosen boundary. Thus 127 + 129 = 256 codes are necessary and sufficient **if the low 22 are literal and both the last 29 and the capped periodic length must be reconstructible**. This is a capacity bound for that representation.

An exact 30-bit decoder for every state is impossible here. For example true 30-bit windows 0x00400000 and 0x20400000 both map to 0x20400000. Each has 22 low zeros and a one at bit 22. This collision disappears in the next raw intermediate when the older bit shifts out. Predictor folding, index collisions and table updates can independently discard information or retain effects beyond an exit.

## Checks and reproduction

* [invariant.sv](invariant.sv) constructs E twice by scanning the true bits. It compares the direct encoding after appending y against the [RTL](../synthesis/phase.svh) acting on the current encoding. It also checks reset, decoding and exact raw exit. Yosys SAT leaves all 158 input bits free. A separate negative control flips age bit 22 on entry to a full match. The script requires a counterexample there, even though the 29 decoded bits are unaffected.
* [exhaust.cpp](exhaust.cpp) calls the actual [C++ model](../e23/phase.hpp) for every encoded state and each input. It checks marker interpretation, recent outcomes, raw exit, entry, elapsed age and saturation against the three cases above. The result covers 1,073,741,824 states and 2,147,483,648 transitions, including the 512 short and 512 full codes.
* [results.txt](results.txt) includes source digests, tool versions and the witnessed failure of the mutated control. The real invariant passed. Run `./run.sh` in this directory using a C++17 compiler, shasum and Yosys with SAT. Set `CXX` and `YOSYS` to binary paths if necessary. The recorded run used Apple Clang 21 and Yosys 0.72 via YoWASP. The script exits successfully only when the exhaustive test and invariant pass and the deliberate mutation fails.
