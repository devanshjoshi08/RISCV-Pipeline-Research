# Membership, pointer reciprocity and live-register identities

## Inputs and checks

Run in interactions. The CBP25 gzipped macro windows are validated against ../inputs/cbp_windows.csv and cbp_extra_windows.csv. Each first window has 2.4M macros, with 800k warm. Direct use of macro records avoids slicing SIMD values by future high bits. screen.cc uses the 192 KiB reference and 64-macro deferred feedback from the branches lane with its supplied source hash and IMLI repairs. score.py checks every base branch and error count against that lane's 18 first windows.

```sh
make absent/screen absent/show absent/return absent/live
python3 absent/run.py screen screen.csv cbp 0
python3 absent/run.py screen extra.csv cbp_extra 0
python3 absent/run.py screen sites.csv cbp 0 sites
python3 absent/score.py
python3 absent/score.py extra.csv
absent/show ../scratch/traces/cbp/int_1_0.gz 0xfffff0d8f2cc 900000 2 32 12
python3 absent/run.py return return.csv cbp,cbp_extra 0
python3 absent/return_score.py
python3 absent/run.py live live.csv cbp,cbp_extra 0
python3 absent/live_score.py
```

## Dynamic marker tests

A temporary marker read might have a predictable equality predicate even when its exact value is hard to predict. In screen.cc require a flags-only conditional with a two-GPR ALU flag writer within 16 macros, a scalar load as one direct operand within 256 macros, and known values for both operands. If both are recent loads, choose the newer as X. At each branch PC, compare PC and load PC triple, fit a test to the **entire measured segment**, granting an oracle logical formula. Require ≥24 cases including ≥3 true and ≥3 false. Try exact equality, low 32-bit equality, order tests and binary mask relations, also inverted. Dynamic requires ≥3 distinct Y values and ≥8 changes each in X and Y. Same-start last scalar read at the same size supplies the old-value comparator, independent of delay. Count intervening stores by start only. This screen cannot identify hidden opcode, width, implicit pair loads, exact store overlaps, local forwarding or timing availability. Equality has priority in classification but several formulas may agree.

| Errors/KI | Initial 18 members | Extra 10 members |
|---|---:|---:|
| Reference | 3.668 | 2.625 |
| Eligible load comparison | 1.218 | 0.721 |
| Dynamic operand with exact formula | 0.702 | 0.603 |
| Dynamic equality | 0.387 | 0.163 |
| Dynamic equality where Y produced at least 32 macros before X | 0.012 | 0.024 |

Of 345 and 389 mistakes in the final row, 280 and 248 remain correctly classified with the prior X value, and 49 and 137 involve a later same-start store and a failing or absent old value. These are nested opportunity counts. Actually trusting old values corrupts many existing correct predictions. Most equality opportunities involve adjacent loads or a later live key. For example, int_1 and int_2 have a common pointer-container scan testing candidate fields, pointer sentinels and nulls. fp_1 primarily compares against a constant 11. Stop the dynamic epoch-predicate hypothesis here.

## Reciprocal pointer loads

For an 8-byte scalar load whose address is directly formed from another such load within ±256 bytes and 256 macros, test if the result equals the earlier load's EA plus a stable offset. Recurse to four producer levels. For each target PC and depth, learn one offset after 64 macros of feedback, requiring four consecutive matches, two varying source addresses and an offset within ±256 bytes. The real latest producer is granted. Exclude trivially correct last value, last stride, [address-value delta](https://hps.ece.utexas.edu/pub/mutlu_micro05.pdf) and exact prior same-address read since last same-start store. A training subtraction sign error was caught before scoring and fixed. Only the corrected return.csv is used.

Of 84.03 eligible reads/KI, 12.14 have a one-step pointer parent. 1.154 have any close return and 0.232 remain after controls. Learned correct/wrong beyond controls is 0.142/0.0015, but only 0.0056 correct/KI were modeled L1 misses. Excluding values already held by an unoverwritten register from a qualifying load leaves 0.006/0.0015. Farther correct residuals are ≤0.0031/KI each. The chance to skip a chain via a reciprocal edge is narrow and mostly repeats live register values.

## Architectural register as a source name

live.cc predicts which of 31 live GPR versions holds a scalar ALU or load result. For each target PC, maintain delayed 64-macro training confidence on every register, increasing by one to 63 on equality with the true value and subtracting eight on failure. Require at least eight points and two changes in matching values. Highest score wins, then latest version. Compare against an independently trained 128-macro dynamic distance selector inspired by [Register Sharing for Equality Prediction](https://doi.org/10.1109/MICRO.2016.7783707), giving the latter veto whenever any distance offers a prediction. This competitor currently restricts source eligibility to single-output macros. Further exclude exact last, stride, address-value delta and same-width recent EA data when those controls would be correct. Such filtering is retrospective, so these are opportunity diagnostics.

Across 44.8M measured macros, 166.37 eligible loads/KI give 17.49 correct and 0.555 wrong/KI from live-name selection, or 5.86/0.124 beyond distance offers. After excluding local and address hits, only 0.732/0.061 remain and 0.0027/KI are correct L1 misses. For scalar ALUs 7.813/0.140 remain, of which 6.897 correct/KI reuse an input operand, including obvious moves. Timing and hardware not justified by the load result. Remaining question is whether conditional dataflow short-circuiting recovers hidden latency even under move elimination.

## Conditional and identity instruction timing

```sh
make absent/select
WA_CACHE=2 python3 absent/run.py select select.csv cbp,cbp_extra 0
python3 absent/select_score.py
```

The shared frontier/cut event graph uses six-wide dispatch and retirement, 384 macros, 10-cycle recovery and 4/13/42/170 demand latencies. WA_CACHE=2 includes outstanding store allocations. Register-only scalar ALUs matching a recorded input can broadcast earlier while retirement still waits for original completion. The first control treats one-input no-flags PCs matching over at least 16 samples with changing inputs and no counterexample as moves. Flags-input matches are conditional-like candidates, as opcodes are unavailable. This optimistic classifier can include arithmetic instructions whose result happens to match an input. Inputs with unknown values or ambiguous SP are excluded. The score script cross-checks all 28 reference counts.

Move elimination yields 0.640% mean. Over that, removing unselected data while retaining flags gives 0.0041%. Removing flags where both inputs equal the result gives 0.0248%. Knowing selection with one ALU cycle yields 0.258%, and direct rename-time forwarding 0.316%. Bypassing every matching binary ALU without flags gives 0.727%. Bypassing all matching ALUs gives 1.071% even when every accidental match is known, no recovery penalty is paid and the value can be supplied as early as rename. See [predicate prediction](https://cseweb.ucsd.edu/~calder/papers/ICS-03-PP.pdf) and [trivial computation bypass](https://experts.umn.edu/en/publications/improving-processor-performance-by-simplifying-and-bypass). No reason to invest in a new mechanism on this evidence.
