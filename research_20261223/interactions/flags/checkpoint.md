# Conditional comparisons and early branch resolution

## Finding on 23 December 2026

One highly regular AArch64 stencil makes an attractive joint predicate lead look large. It is sensitive to prefetch and to whether comparisons are separate branches. Novelty and breadth are weak. Do not escalate this case to a design. Prior art includes [conditional compare](https://patents.google.com/patent/US20130097408A1/en), [independent compare before predicate resolution via a select µop](https://hps.ece.utexas.edu/pub/TR-HPS-2007-003.pdf), [LLVM conditional comparison generation](https://llvm.org/docs/doxygen/group__AArch64CCMP.html), [bias-predicted conditional instructions](https://patents.google.com/patent/US20250036415A1/en), and [if-conversion cost modeling](https://users.elis.ugent.be/~leeckhou/papers/TC17-sander.pdf). Exact AArch64 [CCMP](https://www.scs.stanford.edu/~zyedidia/arm64/ccmp_reg.html) sets an immediate NZCV if its guard is false. Its output when true is the integer comparison result. The branch is the downstream consumer here. No claim about exact opcodes in these traces.

    make absent/.stage/ref.h
    python3 flags/run.py gather
    python3 flags/fast.py
    python3 flags/score.py
    python3 flags/fast.py fit
    SITES=1 python3 flags/fast.py fit
    python3 flags/fit_score.py
    clang++ -std=c++20 -O3 flags/show.cc -lz -o flags/show.tmp
    flags/show.tmp ../scratch/traces/cbp/fp_1_0.gz
    python3 flags/stencil.py
    python3 flags/stencil_score.py
    python3 flags/split.py

Run from interactions. Sources are the checked CBP25 18+10 first windows, 400k warm + 2M measured macros per sample. One process per predictor arm and trace. The flag register is 64, zero register 65. The reused frontier/cut fixed graph has 6-wide rename and retirement, 384 ROB, demand latencies 4/13/42/170, 10-cycle post-resolution delay, 64-macro delayed repaired TAGE-SC-L with immediate drains after a mistake, WA_CACHE=2 including outstanding store allocation. No finite issue resources, DRAM scheduling, wrong paths, or prefetch unless indicated. Time changes are reductions relative to the same graph variant. The graph records correct-path data and branch outcomes only.

## First falsification and evidence

gather.cc and fast.cc find all flag-only writers consuming previous NZCV. There were 1,026 subsequent dependent such writers and a maximum chain length of two in 56M scored macros. In the first 18 members 3.908 mixed flags/KI feed 3.652 conditional branches/KI missing 0.398 times/KI. In ten others, 2.787 feed 2.759 with 0.155 misses/KI. A knowingly impossible rule allowing the mixed output one cycle after whichever arrives first, previous NZCV or all other data, appears to save 29.13% on fp_1_0 and 11.01% compress_3_0. All other individual gains under this rule are below 0.26%.

family.hh and fit.cc enumerate CCMP or CCMN on register or 5-bit immediate operands, both widths, possible operand orders, 14 standard conditions and always. Collect all hypotheses consistent with every NZCV and branch label in the first 400k only. Learn the fallback nibble if observed. Require adjacent branch, integer operands with known sources, 32 training visits and at least two in each direction. At run time two independent sufficiency conditions can let the branch alone resolve sooner.

- Old flags suffice when every surviving guard is false with known fallback.
- Comparison data suffice when all surviving comparison/branch pairs agree that B(compare) equals B(fallback).

These rules use the waiting operand only in held-out scoring. Unknown fallbacks prevent a certificate. The idealized issue proxy grants an early resolution at max(branch rename+2, relevant operands available)+2, leaves retirement constrained by full ordinary completion and charges no resource contention. The clock changes on mispredictions alone because correctly predicted direction has no effect on that graph. Incrementing the delay or swapping direction on exact software branch ordering is tested separately. 32 held-out sites with 90,832 observations pass the evidence gates. On three cases some candidate flags fail, though at least one fits every instance. Zero contradictions occur in certified projected decisions. This does not identify true instructions beyond the modeled family. The flexible first candidate is a weaker diagnostic. Its extra assumptions cannot replace unanimity.

The conservative timing effect is ≥0.03% on only fp_1_0. compress_3_0 has 2,868 affected errors before filtering but the two large sites have unseen fallback for some legal candidates and no early result. The frozen fp_1_0 site at 0xfffff0d55ef8 has 7,795 training instances, 39,539 scored, 12,602 errors. Survivors are unsigned-higher or signed-greater-than guards at 32 or 64 bits, fallback 4 and branch LS or LE. They all reproduce the held-out NZCV and branch. Among errors, 2,329 support old flags, 2,625 support data and 335 both. Their separate modeled gains are 2.518% and 2.529%. Joint is 5.071%, 4.987% with a third cycle. Every true integer subtract producing zero sets C as well as Z, so equality of the full comparison result to fallback NZCV=4 cannot explain this shortcut.

## Prefetch and software controls

stencil.cc freezes this one site's structure in three sibling 2.4M windows. All 141,681 available instances including warmup fit all previously learned functions. Reversing comparison order changes raw flags on 79,074 with no dynamic downstream read detected after the branch. It preserves all observed branch outcomes and is a timing control rather than proof of binary safety. Sources are threshold w5 and neighboring loads w7 and w6. The next-line and next-two-line schemes fire at recorded demand issue in the same 4KiB page. A PC stride variant follows nonzero line steps after two equal deltas. Row uses the center read at 0xfffff0d55e94 to target lines +1, −999, +1001. A candidate expires after 64 baseline demand misses or a subsequent demand. Charge actual issue date plus baseline service time and a 4-cycle minimum for demand. Grant free occupancy, traffic, no contention and no pollution. Baseline fill edges remain. 'launch' and 'matched' include warmup. 'hit' and 'partial' count scored local service changes only. AllL1 and AllL2 cap local demand service, retaining other waits.

|Combined reduction %|fp_1_0|fp_1_1|fp_1_2|
|---|---:|---:|---:|
|None|5.071|5.012|5.658|
|Next|3.537|3.382|3.664|
|Next two|2.716|2.348|2.533|
|Center plus one|2.355|2.118|2.476|
|L2 cap|0.426|0.449|0.496|

These are siblings of one program. The [independent finite timing check](../../verdict/panel.csv) reports 0.29% on fp_1_0 at a longer explicit stream lead. Under the two-line screen, old-only saves 1.15–1.22% and reversed order plus old-only saves 0.98–1.31%.

split.cc builds an ephemeral diagnostic trace preserving both load instructions and all branch outcomes outside the site. Replace CMP L / CCMP R / B.LS by CMP L / B.LS / CMP R / B.LS, dropping the second pair when the first condition suffices. Shift subsequent PCs and direct targets in the local image by one word. The gap control puts a NOP between the first two original instructions with the same address shift. Hold original sample boundaries including the incomplete last pair. Recompute predictions and execution order in new processes. Reversal switches left and right. Raw flag changes on 15,014 events including warmup have no subsequent observed reads. These trace edits do not prove legal static rewriting or equivalent instruction placement.

|Mode|Errors|Cycles|13-cycle cap|
|---|---:|---:|---:|
|Original|29,415|2,394,745|1,162,019|
|Gap|29,406|2,397,668|1,164,592|
|Left first|33,005|2,236,319|1,258,373|
|Right first|33,007|2,238,524|1,257,659|

Little remains for a specialized mechanism in this case. More prediction errors can coincide with fewer cycles because each correction can depend on a different load.

## Native functional and timing controls

    clang++ -std=c++20 -O3 -Wall flags/native.cc flags/native.S -o flags/native.tmp
    otool -tvV flags/native.tmp
    flags/native.tmp > flags/native.csv
    flags/native.tmp > flags/native2.csv
    python3 flags/native_report.py
    python3 flags/native_report.py native2.csv

Unprivileged M5, no frequency or core pinning, concurrent load. 41 randomized paired rounds of 32,768 iterations with assertions on all outputs. A 12-MADD recurrence makes data or prior flags late before CCMP. Matching early-input values vary whether the outcome follows from it, while preserving the actual CCMP flags. ADC consumers remain near 11.5–11.8 ns vs 1.7 ns independent. CSEL sometimes exhibits fast groups around 1.7 ns and slow groups around 11.7 ns irrespective of tested input. Do not interpret that as a measured internal mechanism. A separate matched random branch stream counts all twos among zeroes using six compare sequences. In the balanced case the first run's medians are 8.303 ns both late, 8.288/8.291 ns early comparison, 8.193/8.174 ns early guard and 3.017 ns both inputs early. This does not support a large present short-circuit effect. Alignment, absolute frequency and code placement confound direct comparisons. Native absolute times and percentile intervals are diagnostics only.
