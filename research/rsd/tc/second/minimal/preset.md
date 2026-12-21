# The exact cost of a preset characterization set

For the [specified updater](../encoding/append.svh), observe only bits **0 and 7** of the longest bank's native eight-bit row at one fixed PC. A smallest preset characterization set contains **4,096 words**. Each of its words must have at least **126 inputs**. Repeating each possible 12-bit block to length 126 attains both bounds, taking **516,096 input symbols** in total. There are 127 observations per experiment including time zero.

## What is being counted

The starting points are reachable 64-bit codes with zero-padded prehistory and one new outcome per step. Different raw streams reaching the same code are identified. Inputs are unrestricted binary sequences. The observer sees current and subsequent row bits at all steps, with the common address contribution canceled. No other bank, output or timer is visible. The [reachability and equivalence argument](README.md) gives 2⁶⁴ different behaviors at this interface.

A characterization set is a family of predetermined words. Each word starts afresh from the **same unknown starting state**, as if a copy were available for every experiment. For every pair of states at least one word must produce different output sequences. Distinguishing prefixes count. The length sum charges each input in each experiment, excluding setup, cloning and observations. This cost describes logical tests. It does not require a processor to run such tests or to hold this many checkpoints.

## Lower bound by incompatible prefixes

A full state has one of 4,096 oriented 12-bit phases and countdown `a ∈ {0,…,127}`. Periods dividing 12 are allowed. Each phase has a unique continuing sequence whose first twelve inputs are the original bits 11 down to 0. The countdown after `t` continuing inputs is `max(a−t,0)`. For equal phases, row bit 7 agrees and the difference of row bit 0 is exactly the difference of countdown parity. At the first contrary input both states decode the same newest 63 raw bits and merge on the literal update.

For **each** phase choose the two full states with countdowns 125 and 127. They have the same observed outputs through 125 continuing inputs. At step 126 the countdowns are 0 and 1. A contrary input at any of the first 126 steps merges the pair before any difference has been observed. Thus any word separating the pair must start with that phase's 126 continuing bits. Distinct phases require distinct first twelve bits. Every characterization set must include at least 4,096 words of length at least 126, one per required prefix. A larger set can also include shorter, redundant words.

## Upper bound using those same words

Take the 4,096 required prefixes themselves as the entire set. The following cases exhaust pairs of distinct encoded words.

1. **Both full with equal low 56 bits.** Their phases coincide. For counts `a < b`, unequal parities distinguish immediately. If parity agrees, the matching word at step `a+1` gives 0 and the odd number `b−a−1`, with `a+1 ≤ 126`.
2. **Equal low 56 bits with different high bits at position 63.** Row bit 7 already separates them. This includes the case with exactly one full state, since the two marker values disagree when the shared low 56 are periodic.
3. **A difference in the newest 56 bits, or two non-full states sharing bit 63 with a difference below it.** Let `i` be the newest encoded difference. It is a raw difference and `0 ≤ i ≤ 62`. Choose `t = 63−i`. After these inputs the two raw 64-bit words agree everywhere except at position 63. The choice of phase ensures this difference is visible.

For case 3 with `8 ≤ i ≤ 62`, put `j = max(t,12)`. Then `12 ≤ j ≤ 55`. Position `j` is the old common bit `j−t`, whereas `j−12` is a newly supplied input. One can choose the latter value freely by selecting a phase. Make it contradict the former. Both words fail the low-56 periodicity check, so the entire word is literal and row bit 7 differs.

For `0 ≤ i ≤ 7`, the final 56 newest positions are all newly supplied and periodic. Select a phase whose older extension agrees with the `i` common old bits. This is always possible since `i < 12`. Now the newest 63 positions are periodic. The unequal bit at position 63 makes one history full and the other a short match ending exactly at 63. Their markers disagree. The countdown can alter bits 56 through 62 without affecting row bit 7. This completes the upper bound.

## Consequences and limits

**Even one adaptive experiment without restarting cannot identify every state.** Consider the hard pairs for the zero phase and for the phase having just old bit 11 set in its newest twelve. Both pairs have the same initial two-bit observation. The phase difference occurs at positions 11, 23, 35, 47 and 59. Only 23 and 47 contribute to bit 7 and they cancel. None contributes to bit 0. The required first inputs are opposite. Whichever bit an adaptive policy chooses, one of the two pairs merges immediately.

**Additional visible low row bits.** Observe bit 7 and the `m` lowest row bits for `1 ≤ m ≤ 6`. The same proof gives exactly 4,096 words of minimum worst-case length `128−2^m`. Indeed, a common phase exposes the countdown modulo `2^m` after canceling its common contribution. Counts `127−2^m` and 127 force the required prefix. Any pair of equal residues `a < b` first differs after `a+1 ≤ 128−2^m` continuing bits. All other cases above use at most 63 inputs. At `m=7` full states with different counts separate immediately. The separate [single-word result](horizon.md) then applies.

Characterization sets and the distinction between preset and adaptive experiments are established in [Petrenko and von Bochmann](https://www.site.uottawa.ca/~bochmann/Curriculum/Pub/1996%20-%20On%20fault%20coverage%20of%20tests%20for%20finite%20state%20specifications.pdf#page=8) and [Lee and Yannakakis](https://doi.org/10.1109/5.533956). These counts specialize those concepts to a particular nonlinear encoding, row fold and observation mask. The [prior-art review](review.md) gives the limits of the comparison.

## Independent replay

Run `python3 -B preset.py` for source and archive hashes, the finite phase choices and the six countdown masks. Add `--run` for a single-job Verilator rebuild and exact stdout comparison. This run used Verilator 5.052 and C++17. The [wrapper](preset.sv) includes the original append function and implements the row fold at PC zero. The [test](preset.cpp) also computes the row via byte XOR and scans 191-bit raw histories independently.

[The run](preset.txt) checked 94,142,472 RTL transitions. It exercised all 1,048,576 outgoing edges of full states, all 128 parity signatures per phase, the 516,096 possible first contrary inputs for the 4,096 hard pairs, and the lower-bound pairs for the five extra masks. It also tested 258,048 directed history pairs across every phase and newest-difference position from 0 to 62, and 4,096 short versus full marker pairs. Older tails use a fixed seed. These are examples for the non-full portion of the proof, which ranges over many more states. The wrapper omits the full core, checkpoint logic and predictor tables.
