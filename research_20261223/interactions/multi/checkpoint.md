# AArch64 multi-output timing and register identities

## Reproduction

From the interactions directory, choose the [CBP2025 commit](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0). `git show 607496629452740887dc1b90a46834cc90dda1e0:lib/trace_reader.h` has SHA-256 `a66ebc1f892c67e26b460295e13eafc6bfa7105b99860e3c16c96eb92cfa3b32`. The raw inputs must match both manifests in ../inputs with the corresponding paths under ../scratch/traces. Each sample starts independently. windows 1 and 2 are later contiguous segments of the same member. Treat members within a group as potentially sharing implementations. Sample size is 72 regions across 28 trace members.

```sh
export CBP=/tmp/rsd-e18/cbp
make multi/probe
python3 -B multi/run.py probe rerun.csv cbp,cbp_extra '*'
cmp multi/all.csv multi/rerun.csv
FOCUS=gpr multi/probe ../scratch/traces/cbp/int_0_0.gz int_0_0 2400000 4
FOCUS=drop multi/probe ../scratch/traces/cbp/media_1_0.gz media_1_0 2400000 4
```

`probe.cc` runs the unmodified CBP TraceReader alongside the independent macro parser in ../frontier/trace.hh. It checks macro alignment and total length at runtime. `all.csv` separates the first 800k from the final 1.6M by region=0/1 for descriptive statistics. `probe.csv` contains the first pass on member-start windows. score.py verifies equality of all shared columns.

## Descriptive evidence

[Contest documentation](https://ericrotenberg.wordpress.ncsu.edu/cbp2025-simulator-framework/) describes splitting each output into one or more pieces. [trace_reader.h](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L767-L808) increments the total count only for nonzero vector upper words. Its [emitter](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L618-L665) always advances a vector register after two words. A two-register load returning two zero high words therefore assigns both pieces to the first register. A total byte count of 32 split three ways gives three 10-byte pieces and loses two bytes.

* In 172.8M macros, 43,149 loads drop 45,468 vector register destinations. In 40,555 of those loads two SIMD outputs produce only two pieces. No raw instruction has duplicated nonzero-register output IDs. No raw source is entirely missing from its emitted macro. Unrelated conditional B/C guards using the first input ID for zero tests never encounter A=65 and a nonzero subsequent operand.
* The missing logical writes leave 117,704 later register inputs attached to an older instruction or the initial state, spanning 117,637 macros. Across 117,370 with a known earlier register writer, 34,533 would observe a different low word if that older value were used. This compares raw values for recorded writer IDs. It does not infer per-lane consumption or architectural miscomputation in the trace simulator. Of the stale inputs, 9,218 feed stores, zero directly feed branches. The simulator uses ground truth execution, so it cannot be said to produce actual wrong outputs.
* A separate 24,301 loads lose 28,863 bytes to integer division. On the audit lane's 52-region initial corpus the 12,925 byte-loss events exactly reproduce its diagnostic.
* The [timing model](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L471-L494) reads RF timestamps separately for every piece, then [overwrites the destination](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L622-L632). An earlier piece can write a register used as an input by a later piece in the same macro. There are 3,476,910 such input references spanning 3,410,204 macros. Among them 62,022 use the first source GPR of loads, 7,952 use loaded vector registers and 3,406,936 use vector registers on arithmetic. Without opcodes or lane-read masks, exact physical costs are unknown.

## Counterfactuals

```sh
python3 -B ../audit/cbp_sources.py "$CBP" --dest multi/.tmp/sources
python3 -B multi/timing.py --src multi/.tmp/sources --build --out timing_replay.csv
python3 -B multi/score.py timing_replay.csv
```

The archived runs used the equivalent prior build source in /tmp/tc-slices.EDxG2BWK/m2/large. Build roots are private and must be absent at first build. `--build` may be omitted for subsequent runs of the same script. This reuses ../audit's callback logger, guard and scheduler fixes, and 192 KiB TAGE-SC-L. `timing.py` skips formatting four unused debug strings per micro-op. `slow.csv` checks two cases retaining debug formatting. Default 1024-entry window, 16 ALU and 8 memory lanes, 128 KiB L1, prefetch on, correct-path execution and perfect memory disambiguation. ROI cycles subtract first fetch after 400k macro warmup from the maximum completion, covering 2M macros. The comparator replicates prior audit conditional counts, miss counts and exposure for overlapping inputs. This is a sensitivity experiment in that simulator alone.

The trial format is CRACK then MODE. CRACK 0 is the legacy value-dependent count. CRACK 1 emits one low piece per vector output, CRACK 2 emits two for nonload vector outputs or 16-byte vector load outputs. The latter policies reuse ../audit/crack_probe.py. MODE is additive. 1 reads old input timestamps on paired integer load pieces. 2 reads old inputs on vector-producing pieces. 4 marks repeated destination IDs ready at their maximum completion within this macro. 8 keeps legacy piece counts, sizes and EAs but assigns vector load registers and values in order with high words emitted only when present. This last perturbation cannot remove dependence on future values by construction. In all cases, snapshot the RF before any piece is written and keep the original issue, forwarding and fetch logic.

[CVP2v2](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/README.md#L22) already warns about dropped information when upper lanes are zero and switches to fixed splitting. [Feliu et al. IISWC 2023 §3.1](https://personales.upv.es/jofepre/docs/IISWC_2023.pdf) quantify omitted destinations and base update conflation in ARM conversion to ChampSim. Thus broad trace-quality novelty is weak. The specific cross-piece self-dependency issue persists under fixed counts, making it separable from value leakage.

### Direct timing and functional witnesses

```sh
python3 -B multi/witness.py > multi/witness_replay.csv
cmp multi/witness.csv multi/witness_replay.csv
python3 -B multi/coupled.py --src multi/.tmp/sources --build --names media_1_0 media_1_1 media_0_1 media_2_0 int_0_0 infra_2_0 --modes 0:0 0:6 0:8 0:15 1:7 2:0 2:6 2:7 2:23 2:55 --out coupled_replay.csv
python3 -B multi/score.py timing.csv coupled_replay.csv
python3 -B multi/table.py coupled_replay.csv
```

`witness.py` creates eight artificial records with hand-chosen register IDs and words to isolate each mechanism. These are format-level tests with perfect data cache. The second load piece that reads r6 should use the first macro's r6 from cycle 223. The legacy issue waits to 227 for the first load result. A later SIMD pair writes register 32 twice, leaving 33 attached to an earlier writer. The next ALU uses an earlier 33 availability. A destructive vector ALU can schedule both pieces at cycle 229 with corrected timing. Legacy waits an additional three cycles for its second piece. With three equal-size pieces, a final pair drops two bytes even after remapping the destination IDs.

`timing.csv` uses free-running predictions. On media_1_0, correcting SIMD source readiness and combining output-lane readiness reduces ROI cycles from 394,636 to 367,368 despite measured branch errors rising from 4,278 to 4,327. Including the GPR load correction and destination remapping yields 365,994 cycles and 4,332 errors. Across the other six diagnostic members the SIMD-only change ranges from −1.664% to +0.026%. These CPU regions were chosen using their structural counts and are not an unbiased workload sample.

`coupled.py` records conditional PC, taken flag and miss bit on a baseline run and asserts equality of PC and taken throughout replays. Baseline TAGE training still executes, but only the original branch misses can delay subsequent instructions. It verifies identical conditional and miss counts for all ten variants within a member. This isolates sensitivity to micro-op scheduling from changes in predictor outcomes. Cache order, corrected dependencies, prefetches and resource scheduling may all respond. The four media windows have pinned true-positive SIMD timing sensitivity. In the legacy reader the change ranges from −4.66% to −7.70% ROI cycles. At fixed split policy 2 it ranges from −6.61% to −9.83%. The second media_1 member window is a phase check on the same trace, not an independent program. The audit lane independently reproduced the original free-running legacy sensitivity and the fixed-width contrast without pinning, 408,426 to 366,882 on media_1_0. This corroborates simulator dependence on instruction representation. These figures are not processor speedups.

MODE 16 also accesses a second cache line per split piece where applicable. Each load byte lacking forwarding uses its own line's availability. A split store conservatively keeps all bytes live until both lines return. Extra transactions are instantaneous at the modeled issue point with no extra port or MSHR charge. MODE 32 marks all observed load results in the same macro ready only once every load destination is ready. This adverse sensitivity retains separate readiness for any base update, no new ports, and the same lane reservations.

`table.csv` compares identical branch error streams. Paired-release sensitivity is 0.000–0.147% across the six cases. In infra_2_0 the 285,944 multi-register loads include 35,730 with uneven output arrival and a sum of 269,978 cycles between their earliest and latest results, yet the adverse joint-ready schedule adds just 15 cycles to a region of 835,627 cycles. Additional cache-line requests change ROI by −0.207% to +0.177%. Raw overlap counts badly overstate the case for paired-result hardware. The single 128-bit issue versus nominal two 64-bit pieces comparison changes infra_2_0 cycles by 9.16%, principally changing resource pressure. That comparison is not area-, bandwidth- or operation-matched. Paired-release research deferred.

## Shuffle elimination

```sh
make multi/permute
python3 -B multi/run.py permute permute_replay.csv cbp,cbp_extra 0
python3 -B multi/run.py permute permute_next_replay.csv cbp,cbp_extra 1
python3 -B multi/ports.py
python3 -B multi/portscore.py > multi/portscore_replay.csv
```

`permute.csv` and `permute_next.csv` predate the extra port labels. The finite-port runner compares every original field of the unbounded-port control against them. Each PC is fitted in the first 800k macros to a consistent output rearrangement of one to three vector operands, at 64/32/16/8-bit granularity. Require at least 16 observations, four output changes, a nonzero upper word somewhere and uniquely determined mapping, preferring identity copies. On the following 1.6M, credit only exact matches, ignoring prediction and verification costs. This is optimistic: some sites have counterexamples, other true shuffles may lack enough variable data. A static PC mapping could be an observed consequence of saturating or narrowing arithmetic. The traces omit opcodes. Some store records with an update flag produce register 0/1 values in a non-input GPR. These are treated as ordinary one-cycle stores with an output, because a true base update has no obvious parent. The 28+28 windows include 1,505 + 2,404 such stores in web.

Compare six-wide correct-path rename and retirement, ROB 384, one-cycle scalar and three-cycle vector ALU, four-cycle loads and one-cycle explicit base writebacks. No memory disambiguation, data misses or forwarding. TAGE-SC-L labels use the same corrected immediate-history and 64-macro lag reference as ../branches. SIMD scheduling optionally limits vector issue to two or four per cycle with one or two of those slots available for inferred shuffles. A unit-cost shuffle control is compared against free aliases at rename, after free whole-register moves and broadcasts. An optimistic paired fusion control lets consecutive complementary byte selections with identical still-live inputs share one issue, producing both results. No price assigned for physical name retention, lane regrouping, crossbars, alias expansion, normalized stores or replay.

Only four of 28 members have repeatable nontrivial permutations in both windows. For media_2_0 all 60,656 held-out two-input patterns are adjacent complementary pairs. For media_0_0 and media_1_0, 93.9% and 86.95% of nontrivial permutation instances respectively share exact PC and static byte mapping with the other member, so treat them as a common family. At four vector slots, two shuffle slots and pair fusion the media upper estimates are only 0.12–0.38% cycle speedup. At two vector slots and one shuffle slot they reach 0.46–2.68%. The nonmedia int_5_0 shows 0.92% and 1.47%, falling to 0.24% and 0.42% in the next window. Its only two nonidentity sites both have observed mismatches. Conventional complementary fusion and bandwidth reduce the opportunity. Deferring arbitrary shuffle elimination. Related [compiler-side shuffle elimination](https://patents.google.com/patent/US20220197614A1/en) and [transpose at load time](https://patents.google.com/patent/US20200201640A1/en) also weaken novelty.

## Held-out SIMD semantics

[Protocol](SEMANTIC_PROTOCOL.md) precedes selective timing. Prescreened class-6 operations with one SIMD output also in the source list and all sources SIMD. Fit each first-window PC against 169 integer NEON lane functions. Require a stable source and destination signature, at least 64 known observations, at least 16 distinct results in each half, and exact matches on all known results. Prior aggregate timings and some developmental examples were available. This is phase transfer on selected traces.

```sh
shasum -a256 -c multi/SEMANTIC_PROTOCOL.sha256
make multi/semantic multi/satd
python3 multi/semantics.py 1
python3 multi/semantics.py 2
python3 multi/coupled.py --build --names media_2_1 media_1_1 media_0_1 fp_2_1 --modes 2:0 2:6 2:134 2:262 2:70 --selection multi/semantic_1.csv --out restricted_1.csv
python3 multi/coupled.py --names media_1_2 media_0_2 --modes 2:0 2:6 2:134 2:262 2:70 --selection multi/semantic_2.csv --out restricted_2.csv
python3 multi/score.py restricted_1.csv restricted_2.csv
(multi/satd ../scratch/traces/cbp/media_2_0.gz media_2_0; multi/satd ../scratch/traces/cbp/media_2_1.gz media_2_1 | tail -n1) > multi/satd.csv
```

The one-candidate group consists of 261 member-PC pairs covering 219 addresses across four first windows. In second windows, all 303,772 results are exact. In third windows from two members, 79,775 known results match, 33 lack some initial operand. This validates a possible function within this library. Other functions or opcodes may give the same results. The broader any-candidate group has 22 then 20 errors. Selecting sites that also show separate low- and high-half sensitivity to the old destination, without requiring unique candidates, leaves 5 then 4 errors.

Correcting register-map publication exclusively at the one-candidate sites (134) reduces modeled cycles by 1.073%, 2.566%, 2.941%, 0.380% on the four second windows in command order, then 3.270%, 3.860% on two third windows. Only training data determines site eligibility. The replay integrity check uses held-out ROI counts. Modes 262 and 70 cover the two counterexample-bearing groups. All comparisons pin the uncorrected branch error stream, same 400k warmup and 2M ROI.

A separate scalar implementation matched a proposed 36-op transform and return starting at PC 0xffff7fbebd4c. See the public [x264 helper](https://github.com/mirror/x264/blob/c24e06c2e184345ceb33eb20a15d1024d9fd3497/common/aarch64/pixel-a.S#L572-L600) and [macro definitions](https://github.com/mirror/x264/blob/c24e06c2e184345ceb33eb20a15d1024d9fd3497/common/aarch64/asm.S#L127-L141). Across 11,373 complete sequences in media_2_0 and media_2_1, all 409,428 vector operations match their source/destination IDs and all 128 result bits. Of these 113,730 reuse the destination as a source. Binary identity remains unknown.

## Legal encodings

[Protocol](NATIVE_PROTOCOL.md) and [opcodes](opcodes.csv) for a paired executable witness on Apple M5. A 36-op transform and 12 feedback operations form a dependent recurrence, unrolled four times followed by a scalar decrement and CBNZ. Only caller-saved registers used. Change the destinations of eight ABS and the corresponding UMAX sources. Both functions are 4 KiB aligned and differ on 48 of 215 words. Checked relocatable and linked bytes match. Concatenated payload SHA-256 is e1dd5fad1232c61656f98ee836651b52d0dac525a150a5b6ef6008edb656f4be.

```sh
shasum -a256 -c multi/NATIVE_PROTOCOL.sha256
make multi/.tmp/kernel
(cd multi/.tmp && ./kernel > ../native_check.csv)
multi/.tmp/kernel time > multi/native_time.csv
# Requires the existing private large-profile probe from timing.py --build
python3 multi/native_replay.py
python3 multi/synthesis.py
```

kernel.cc decodes those words, checks every dynamic producer and result between variants, emits address-normalized CBP traces, and verifies native final outputs on 1, 2, 17, 101 and 6,000 iterations. The 6,000 iteration traces share 1,164,021 macros and 1,932,011 dynamic input edges. Source/destination overlaps fall from 240,000 to zero. At fixed double width, uncorrected publication yields 378,322 versus 331,033 ROI cycles (−12.50%). Simultaneous publication yields 331,033 for both. After erasing SIMD names from the four operand fields, all 2,316,029 timing rows have identical stream SHA-256 for the corrected pair and uncorrected fresh encoding. Single-piece width yields 331,252 for all cases and identical normalized timing.

The separate native test includes four warm pairs, then 31 randomized pairs of 100,000 iterations. All native final outputs match. Fresh divided by in-place time has median 1.00051, inclusive quartiles 0.97717 and 1.09194. Fresh wins 15/31 pairs. Concurrent experiments, OS scheduling and DVFS limit interpretation. This is a simulator dependence witness. There is no evidence for a native speedup or a claim that all actual cores are insensitive to naming.
