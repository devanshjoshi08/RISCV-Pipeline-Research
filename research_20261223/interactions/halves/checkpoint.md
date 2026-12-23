# Raw paired operands and missing-write evidence

Run from interactions using the same manifests as [the macro reader study](../multi/checkpoint.md). 72 windows of 2.4M uncracked macros. 28 first windows and 44 later windows, including multiple chunks and related binaries.

    for x in witness inspect around shapes hidden frame; do clang++ -std=c++20 -O3 -Wall -lz halves/$x.cc -o halves/$x.tmp; done
    run_halves() { python3 multi/run.py ../halves/$1.tmp ../halves/$2.csv cbp,cbp_extra "$3" "${@:4}"; }
    run_halves witness order 0
    INFER=1 run_halves witness amended 0
    run_halves witness all '*'
    INFER=1 run_halves witness all_amended '*'
    NO_KERNEL=1 INFER=1 run_halves witness proven '*'
    cmp halves/proven.csv halves/all_amended.csv
    python3 halves/aggregate.py halves/{order,amended,all,all_amended}.csv
    run_halves frame frames '*'
    run_halves shapes shapes 0
    run_halves hidden hidden '*' 0
    run_halves hidden placebo '*' 1
    python3 halves/hidden_score.py halves/{hidden,placebo}.csv
    halves/inspect.tmp ../scratch/traces/cbp_extra/int_4_0.gz 159010 > halves/int4.txt
    halves/inspect.tmp ../scratch/traces/cbp/media_0_0.gz 2355125 > halves/media0.txt
    halves/around.tmp ../scratch/traces/cbp_extra/int_4_0.gz 127725 159010 0xffffffff7c18 > halves/int4_near.txt
    halves/around.tmp ../scratch/traces/cbp/media_0_0.gz 2355126 2372706 0xfffefe7c3bf0 > halves/media0_near.txt

## Independent discriminators

Raw register order puts the high-address half **first** for observed GPR pairs. [CBP25 reader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h) maps pieces in increasing address order. Independent of the memory lane, witness.cc reads via frontier::Source and uses register observations in either time direction. Require a 4- or 8-byte aligned-width datum (minimum alignment 4), both payload values known, and an exact-width single-register reference to one or both halves. Exclude data X31, allow store XZR, clear provenance at control discontinuities and invalidate all 4B words touched by any intervening observed store. The two halves, if seen, must both agree. Count the pair operation once in each applicable comparison, omitting ties below. No inference about SIMD pairs or unexamined opcodes. Columns are not disjoint.

| Comparison | Descending only | Ascending only | Neither | Both halves corroborate descending |
|---|---:|---:|---:|---:|
| Earlier scalar read → pair read |314190|0|811|75077|
| Pair read → later scalar read |272004|0|342|117583|
| Earlier scalar store → pair read |606308|0|643|344236|
| Pair store → later scalar read |665827|0|342|199924|

The [AAPCS64 frame rule](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst#the-frame-pointer) places FP at the lower address and LR at the upper where frame records are maintained. Require the recorded continuation of a recent call, aligned SP-relative frame, X29 assigned from SP to that frame, later matching pair restore without overlapping writes and exact RET. All 1,117,358 such sequences have X30 before X29 in both raw lists. 937,219 have a parent pointing to another observed installed frame. Marginal push and restore counts in frames.csv are stored at dummy index 0 in the other dimension. The joint close columns use both indices.

## Attribution

Three inferred sites eliminate all observed neither cases and retain every descending-only count. At …d48a9000, the record has an aligned address in X3, type 0 and no output, advancing +64 in a zeroing loop. At …7fc54480/4 two type 6 no-output operations have operands X23 or X10, X9 and vector V0. Test writing both 64-bit words starting at base. [Independent index audit](../../literature/pair/index.csv) finds X9=0 and V0.lo=V0.hi in all 596 observations. The archived scripts add X9×8, always zero here. This term has no evidentiary value and must be discarded outside these observations. In fact [STR Q register offset](https://www.scs.stanford.edu/~zyedidia/arm64/str_reg_fpsimd.html) permits shifts 0 or 4. Exact opcode, scaling and vector half order are unidentified. Three extra kernel page-clear candidates match [the Linux routine](https://github.com/torvalds/linux/blob/v5.10/arch/arm64/lib/clear_page.S) but give only three observed words and no disagreements. They are excluded in proven.csv, identical to all_amended.csv. [CVP2](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/README.md#L5-L22) already discusses missing store information and data-cache zeroing.

hidden.cc checks the first following recorded 8-byte aligned GPR observation before explicit overwrites and reports whether an older observed value differs. First 28 windows, 13,282/13,282 zero-region matches and 380/380 SIMD matches, resolving 687+294 changed words. Same sites in 44 later windows give 17,751/17,751 and 812/812 with 881+628 changed words. Moving candidates by +4096 bytes and +128 bytes respectively produces 1,088+252 new disagreements in later windows. Candidate selection was informed by the first windows. Zero-region changed-word support is from int_4 and vector support from media_0/1.

## Timing

    python3 halves/pip.py initial.csv 2.7.0,2.7.3,2.7.1,2.7.2 int_1_0 int_4_0 infra_2_0
    PROFILE=large python3 halves/pip.py baseline.csv 2.7.0,2.7.1,2.7.2 int_1_0 int_4_0 infra_2_0
    python3 halves/pip.py next.csv 2.7.0,2.7.1,2.7.2 int_1_1 int_2_0
    PROFILE=large python3 halves/pip.py next_large.csv 2.7.0,2.7.1,2.7.2 int_1_1 int_2_0
    python3 halves/compare.py halves/{initial,baseline,next,next_large}.csv
    python3 halves/effect.py sensitivity.csv int_4_0 int_4_1 media_0_0 media_0_1
    python3 halves/summary.py

All private variants use CRACK 2 MULTI 7 with 400k warm + 2M scored. Order 0 leaves original pairing. Order 3 flips paired addresses at predictor callbacks alone, leaving identical conditional prediction, fetch and execute digests in three initial PIP cases. IFOR address callbacks are empty, ASCIZ interest excludes sizes above two. Order 1 reverses scheduled and reported addresses. Order 2 reverses the operand/value order with addresses increasing. Both 1 and 2 represent the same logical mapping. PIP minus large TAGE-SC-L cycles at int_1_0 are +2777, +914, −3715 in 0/1/2 with corresponding direction error differences +270, +215, +6. This sign change vanishes in int_1_1. At int_2_0 error gaps +41,+210,−3 coexist with positive clock gaps. No robust ranking claim.

Effect.py replaces the three witnessed sites by stores on the order-1 TAGE schedule. Model one piece, same input readiness and synthesized memory address based only on earlier registers. No cross-line handling for one split SIMD event. Tape 1 records every predicted direction and PC from baseline, 2 replays and checks PC, true label and digest. Added 1 uses normal write allocation. Added 2 keeps zero stores out of cache, 3 installs zero lines in L1 without requesting lower memory on a miss. Fixed baseline errors, int_4_0/1 changes of +280/+628, 0/0 and +280/+678 clocks, maximum +0.121%. Two media windows have 78/126 load pieces still forwarding at least one tagged byte, 2/0 address generations preceding the newly tagged store and 1/0 additional waits. Fixed-error cycle change 0/0. The simulator processes memory events in macro order with future issue timestamps, which can manufacture order and service effects. Free-run errors change +20,−96,−61,+15 on these four windows, clocks −541,−325,−1268,+202. Strong semantic evidence with weak fixed-timing impact.
