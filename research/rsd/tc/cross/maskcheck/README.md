# Longer providers mask this isolated counter construction

Raw, Q and the older-bit control yield **identical steady errors per period** in this serial SoomRV TAGE replay. The input challenges the W-bit bank on a run of at least 2W zeros. A longer bank wins every such request in all 72 arms. Every remaining error comes from the 64-bit bank. This experiment tests one packet address and one sequence family at the predictor interface. It says nothing about cycles, speculative execution, delayed overlapping training or a loop override.

| M | Ideal static pooled / Q | Ideal 2-bit pooled / Q | TAGE W=4 | TAGE W=8 | TAGE W=16 |
|---:|---:|---:|---:|---:|---:|
| 0 | 3 / 2 | 3 / 3 | 0 | 0 | 1 |
| 1 | 4 / 3 | 4 / 5 | 0 | 0 | 5 |
| 4 | 7 / 6 | 7 / 11 | 0 | 1 | 4 |
| 16 | 19 / 18 | 19 / 35 | 1 | 1 | 4 |

Each TAGE entry holds for all three modes at both four and five clocks per branch. W names the **stream**, with all five tagged banks enabled throughout. On the W bank the Q comparison is true for exactly 2M+5 of the (M+3)(2W+2)−1 branches in each period. The older-bit test fires M+3 times on each short bank. In the W=16, M=16 stream, Q fires on 493, 341 and 37 of 645 requests at widths 4, 8 and 16 respectively. [All per-bank counts](summary.csv) include the matching-tag count on the 2W-zero requests. At W=8 every one of these requests hits the W tag with four clocks per branch and none does with five. Longer banks still supply every vote.

## Input and ideal check

With newest outcome in bit zero and zero-filled history, issue T then H−1 blocks of N^(2W) T. Repeat a period comprising M blocks of N^(2W+1) T, H blocks of N^(2W) T and one N^(2W+H) T. Only H=2 is used in RTL.

The ideal dictionaries key on the newest W bits x or on (x, adjacent W bits equal). Static cost sums the minority count per key over one period. Adaptive counters start at 0, saturate at 2H−1, predict T at H or above and update by one after prediction. For H≥2 only x=0 sees T. After the prefix the pooled zero key is at 1 and the split zero key with equal halves is at H. The other split zero key sees only N. Every block drives the pooled counter to 0 before T. The equal child sees M pairs NT, then H taken requests, then H not-taken requests and T. Each pair misses twice, the T run saturates, and the final H+1 requests all miss and restore H. Thus static errors fall from M+H+1 to M+H while adaptive errors rise from M+H+1 to 2M+H+1. [check.py](check.py) replays the actual outcomes, checking the formulas for H in {2,3,4,5,8,16} and W in {1,2,4,8,16,32}.

## RTL and repeatability

[stage.py](stage.py) checks the [upstream sources](https://github.com/mathis-s/SoomRV/tree/e680967754fc79d727e9919011e5cdcaee2cdb25/src), keeps both table modules intact and applies the study's [three automatic-local declarations](../../second/core/adapter.py) to the native TAGE predictor. Its second instance adds only the six key edits extracted from [window/patch.py](../window/patch.py) and a mode input. Mode 0 is raw, 1 XORs equality into row bit 7 and tag bit 8, and 2 uses history bit k at width k instead. Both ports change at k=4,8,16. The native 4096-entry base, five 256-entry tagged tables, reset tags of zero without a separate valid bit, allocation LFSR and periodic usefulness clearing are preserved.

[replay.cpp](replay.cpp) drives [bench.sv](bench.sv) at halfword fetch address 0x40000058. Each arm starts anew with one reset edge and 4096 idle clearing edges. A read edge captures the prediction, then a training edge uses the same pre-outcome history, address, provider, prediction and alternate with the actual outcome. The next edge commits the counter update. One or two additional idle edges precede the next read. Every request checks both ports against independent row and tag calculations. Mode 0 also checks both instances' keys, predictions, alternates, matches, provider IDs and allocation signals. No table contents are forced.

The [compressed records](records.csv.xz) cover 18,746,832 transactions including the prefix (period −1), 512 warm-up periods and 1024 measured periods per arm. For each arm all recorded counts repeat by zero-based period 4. The checker independently verifies feature counts, coverage and the measured tail. A fixed error schedule follows here even though the full RTL state need not recur. Take four measured periods after the 64-bit history is periodic. Only the longest bank misses, so allocation is impossible. Fixed tags imply identical providers at each period offset. With spaced training, each row follows a fixed monotone map on four counter states over one period. Iteration must stabilize after at most three applications. The fourth period therefore repeats indefinitely. The LFSR and aging can change allocation choices only if an error has an eligible longer bank.

## Reproduce

Run in this directory with standard Python 3 and assertions enabled. The optional second command uses a checkout of the pinned revision, Verilator (tested with 5.052), Make, a C++ compiler and a new scratch path. It checks the complete uncompressed records by SHA-256 and compares the summary.

```sh
set -eo pipefail
python3 -B check.py | cmp - summary.csv
bash run.sh "$SOOM" "$WORK"
```
