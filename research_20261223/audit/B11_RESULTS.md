# Physical history conflicts in TAGE allocation

## Scope and implementation

This is an independent full-scheduler reimplementation of the branch agent's exact and 128-row experiments. `B11_PROTOCOL.md`, `B11_KEYED.md` and `B11_BUDGET.md` fix the panels and endpoints. No traces from CBP member 3 or later were read. The 12 windows span six families, each with two first chunks. Member 1 is transfer for this screen, not an untouched holdout for the broader team. Each window warms 800k macros and measures the next 1.6M. Simulations train from the beginning and run in separate processes. Digests, cycle starts and raw arm totals are in the CSV files.

The upstream simulator uses data-independent two-lane vector cracking, a 192 KiB reference header and a common IMLI reset control. The direction map uses the most recent observed taken target's sign and is unbounded. The upstream speculative path receives true outcomes immediately and omits wrong-path instructions. Our reference records are appended at the end of the execution callback only. At update, all 21 active physical index/tag pairs matched their prediction-time copies on every executed conditional, including warmup. The predictor re-evaluates prior direction using current tables and saved histories, which need not equal the issued direction. This behavior is common to all arms. Dynamic PC, macro ordinal and truth sequences are checked pairwise. Prefixes through the first actual skip agree byte-for-byte with the matching base. Training callbacks that never run at trace end are excluded from the allocation counts but predictions are scored through the end. The native plain panel contains 2,444,454 measured conditionals and 2,444,296 observed execution callbacks belonging to the measured region.

## Exact four records per outcome

Positive error and cycle differences favor the changed predictor. From `b11_score.txt`, each row pools six windows.

| Member | Random choices | Condition | Plain errors | Saved less lost | Fewer cycles | Error wins | Net outside web |
|---|---|---|---:|---:|---:|---:|---:|
| 0 | native | opposite | 28,944 | 92 | 5,082 | 3 | −1 |
| 0 | native | older + 2 cycles | 28,944 | 92 | 6,382 | 2 | 13 |
| 0 | native | same | 28,944 | −303 | −4,156 | 0 | −224 |
| 1 | native | opposite | 51,406 | 330 | −1,457 | 6 | 236 |
| 1 | native | older + 2 cycles | 51,406 | 204 | 514 | 4 | 146 |
| 1 | native | same | 51,406 | −180 | 3,474 | 3 | −160 |
| 0 | keyed 0 | opposite | 28,929 | 130 | 2,017 | 4 | 22 |
| 0 | keyed 1 | opposite | 29,135 | 390 | 7,862 | 5 | 182 |
| 1 | keyed 0 | opposite | 51,567 | 454 | 7,471 | 5 | 350 |
| 1 | keyed 1 | opposite | 51,313 | 134 | 1,163 | 4 | 44 |

The initial six cases passed the prespecified trigger by a narrow margin. The unbounded opposite arm saves 422 of 80,350 native errors across both members (0.022 MPKI) with 9,276 repairs and 8,854 regressions. Keyed choices produce +584 and +524. These are distinct allocation randomization models, not an estimate of sampling uncertainty. The same-direction control loses 483 errors, but vetoes only 15,126 candidates versus 30,161. It does not control equal pruning rate.

Of those 30,161 native opposite rejections, 28,848 would have replaced, 896 weakened stronger entries and 417 charged usefulness pressure at the moment of inspection. These are local actions, not the final change in number of writes. Actual writes fall from 124,679 to 124,017. No usefulness reset sweep fired. There were 95 same-cycle-only matches and zero younger-only matches. The older + 2 constraint removed 156 matches on the native opposite trajectory if applied locally. Applied endogenously it saved 296 total errors. Strict mode leaves completion-ordered rings, allowing younger fills to displace older records.

The exact filter is an opportunity screen. A straightforward encoding of each physical key set costs 6×25 + 15×30 = 600 bits. Adjacent paired histories can be represented once using the index XOR tag relation, and two starting banks recover interleaving. This gives 4×21 + 10×25 + 4 + 5 = 343 bits per example before PC tags, counts, forwarding and any checkpoint cost. Eight examples and full-PC coverage are expensive.

## Budget and timing

Removing two high banks frees 73,728 modeled bits. A two-way array with 128 total rows, ten tag bits, two 3-bit counts, eight 67-bit signatures and one LRU bit per set uses 70,720 bits. Adding two 2-bit ring pointers per row as implemented costs another 512 bits. Two zero counts mark invalid rows. The exact reference map in the simulator is for diagnostic counting only. Compact accepts only an adjacent fingerprint pair (except shortest) in the same example and never tests the longest history. The PC mixer includes two 64-bit multiplies. Physical porting, checkpoint extraction, bypassing and timing were not charged.

Each of the twelve native full plain replays exactly reproduced the original conditional PC, outcome, prediction, timing and ordinal stream hash and cycle count.

| Test | Member 0 fewer errors | Member 1 fewer errors | Pooled fewer errors | Pooled fewer cycles |
|---|---:|---:|---:|---:|
| 18 high banks vs full 20 | −13 | −21 | −34 | −224 |
| 18 with compact filter vs 18 | 36 | −24 | 12 | 1,671 |
| 18 with compact filter vs full 20 | 23 | −45 | −22 | 1,447 |

The compact arm repairs 8,239 errors and introduces 8,261 relative to full plain. Cycle movement is 0.020% of 7,185,145. This does not establish a CBP gain. Of 14,779 candidate skips, 2,335 have no agreeing exact prior opposite example, including 1,923 in the FP and integer windows. Of 15,364 exact admissible conflicts observed on this compact trajectory, 2,920 escape. These are conditional on the visited candidates, covering capacity, false tags, fingerprints, the adjacent-match rule and the missing longest history. They do not identify the individual cause. A related synthetic diagnostic is in the literature agent's `witness.md`. On the compact arm 819,006 of 2,444,291 measured update calls follow another in the same simulated cycle, with a maximum of 16 in one cycle. In 165,902 cases the most recent same-cycle update to the same set targeted the same PC. Instantaneous forwarding and free update bandwidth are optimistic.

Branch stall is measured after nonbranch fetch constraints as the missed branch's extra immediate wait prior to allowing the next fetch. It is not a causal cycle benefit. The 8,239 removed misses eliminate 347,838 immediate stall cycles and the introduced misses add 340,151. The difference of 7,687 falls to 1,914 if stalls are capped at 64 cycles for diagnosis. Shared misses add 4,151 cycles. The end-to-end difference is just 1,447 cycles. In int member 1 alone the removed/introduced uncapped stall difference is +7,001 despite 138 more errors, a −4,659 shared-miss term, and 2,109 more total cycles. Dynamic scheduling matters.

Across one native and two event-keyed models the median per-window range is 47 plain errors and 1,467 plain cycles. For paired unbounded gains, median ranges are 52 errors and 1,700.5 cycles. Signs switch across models on seven of twelve windows by either metric. To put 0.03 MPKI in context, 48 misses at each window's median stall give a median of 912 immediate cycles. The paired range exceeds that reference in nine windows, eight if using a 64-cycle-capped mean and four with an uncapped mean. These are descriptive sensitivity comparisons, not a minimum detectable effect or variance estimate.

## Interpretation and reproduction

[PatternFinder](https://www.ele.uri.edu/faculty/sendag/pattern/pattern_analysis.pdf) already studies confident history lengths with suffix tries. [Seznec's FILTERALLOCATION](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h) guides allocation using weak-provider correctness and misprediction behavior. For novelty, the issue is evidence of ambiguity at a candidate destination that may never have held an entry. A comparison with these stronger allocation rules and hardware timing remains open. Generalization to server data is unresolved by this CBP-only test. Further CBP validation of this budgeted implementation is low priority.

Use a C++17 compiler, zlib, Python 3.10 or later, fixed inputs under `../scratch/traces/cbp` and the source reconstruction paths in `CHECKPOINT.md`. Run in this directory. Redirect to fresh names for replays.

```sh
shasum -a 256 -c b11_checksums.sha256
python3 -B b11.py > replay_native0.csv
python3 -B b11.py --member 1 > replay_native1.csv
python3 -B b11_keyed.py > replay_keys.csv
python3 -B b11_budget.py > replay_budget.csv
cmp replay_native0.csv b11_base.csv
cmp replay_native1.csv b11_member1.csv
cmp replay_keys.csv b11_keys.csv
cmp replay_budget.csv b11_budget.csv
python3 -B b11_score.py | cmp - b11_score.txt
python3 -B b11_timing.py 2>replay_timing.txt | cmp - b11_timing.csv
cmp replay_timing.txt b11_timing.txt
```

`b11_budget.csv` includes one row per full and reduced plain run, then two contrasts of the same compact run. The compact contrast uses reduced plain, `compact_full` uses full plain. Candidate-match fields such as same-cycle and strict refer to exact witnesses, while filtered and action counts refer to actual compact vetoes. `b11_native.log` is an early build failure. The initial budget run in `b11_budget_gateverify.*` was stopped by the full-exact filter assertion when fingerprints disagreed. The corrected assertion checks `filtered = matches + false_reject − missed_reject`. No failed run is included in aggregates.
