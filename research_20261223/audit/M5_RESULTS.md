# M5 two-store recurrence

## Scope and reproduction

One Apple M5 host, Darwin arm64. One unpinned thread, default environment. Measurements are steady-clock nanoseconds per iteration with barriers at timing boundaries. DVFS, OS placement and shared activity are uncontrolled. Each timed loop has an output and memory check, except the separate continuity test which checks final low-word recurrence and the exact final value for constant alias cases. There is no direct PMU or circuit evidence.

Run from this directory. Send regenerated samples to separate filenames before comparing. The generated assembly files are included.

```
c++ -O3 -std=c++20 m5_alias.cc m5_alias.S -o m5_alias
./m5_alias > alias-repeat.csv
python3 -B m5_score.py alias-repeat.csv
c++ -O3 -std=c++20 m5_wait.cc m5_wait.S -o m5_wait
./m5_wait > wait-repeat.csv
python3 -B m5_wait_score.py wait-repeat.csv
c++ -O3 -std=c++20 m5_common.cc m5_common.S -o m5_common
./m5_common > common-repeat.csv
./m5_common 1321 > common-repeat2.csv
python3 -B m5_common_score.py common-repeat.csv common-repeat2.csv
c++ -O3 -std=c++20 m5_steady.cc m5_wait.S -o m5_steady
./m5_steady > steady-repeat.csv
./m5_steady 921 > steady-repeat2.csv
python3 -B m5_steady_score.py steady-repeat.csv steady-repeat2.csv
```

The steady wrapper's inclusion of renamed `main` from the reference driver can trigger a non-void warning on an unused function. Both drivers terminate normally. The following commands use a private directory so the ABBA score script finds its relative filenames.

```
d=$(mktemp -d)
cp m5_swap.{cc,S,inc} m5_swap_{check,score}.py "$d"
(
cd "$d"
for q in 0 1
do
    c++ -O3 -std=c++20 -DSWAP=$q m5_swap.cc m5_swap.S -o m5_swap$q
done
python3 -B m5_swap_check.py
./m5_swap0 1342 > m5_swap_1342_0.csv
./m5_swap1 1342 > m5_swap_1342_1.csv
./m5_swap1 1551 > m5_swap_1551_1.csv
./m5_swap0 1551 > m5_swap_1551_0.csv
python3 -B m5_swap_score.py
)
```

## What survived

An older 8-byte store writes the recurrent increment. A younger 8-byte store uses a data-dependent hash to select base or base+8 and writes that increment plus 2^32. A final load reads base and feeds the next iteration. Both address modes compute base + (operand AND zero), where zero is a runtime input. The early operand is an already available copy of base. The late operand is the younger store address. Both loops have identical data, memory traffic and control. Only one source register of AND changes.

The pilot (`m5_alias.csv`) used an independent binary hash and found virtually no timing change between identical and differing payloads at steady 50% and 100% alias, even if the candidate stores from exactly the older register. Truncating the load to 32 bits cut the always-alias short loop from 10.39 to 4.29 ns. In `m5_wait.csv`, at 63/64 alias, the added dependency reduced 10.62 to 4.80 ns in the short loop and 15.38 to 9.53 ns in the long loop. An independent agent reproduced this comparison. Rerouting the first store to +16 at 100% alias also reduced time, from 10.81 to 3.88 ns short and 15.60 to 6.10 ns long, with the same loaded data. This comparison changes memory addresses. Some 100% alias treatments are bimodal.

In matched executable images `m5_swap_*.csv`, the probe region differs only in 32 AND source registers over 2,832 disassembly lines. ABBA ordering crosses eight loop offsets, two addressing modes and two lengths. Ratios are medians of paired times, early divided by late. Absolute PCs across images may vary with ASLR.

| Hash rounds | Load | 63/64 early | 63/64 late | 63/64 ratio | Per-offset ratio range | 16/64 ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Base | 10.47 | 4.73 | 2.232 | 2.210–2.242 | 0.874 |
| 1 | Indexed | 10.47 | 4.55 | 2.286 | 2.217–2.332 | 0.702 |
| 5 | Base | 15.17 | 9.39 | 1.619 | 1.259–1.633 | 0.498 |
| 5 | Indexed | 15.21 | 9.25 | 1.644 | 1.588–1.664 | 0.504 |

Every layout passed the 1.25× threshold at 63/64. None passed at 16/64. Sham medians for 63/64 range from 0.986 to 1.005. One individual short sham layout is 0.480, so apparent single-layout gains need cautious interpretation. Six successive 131,072-iteration phases after warmup (`m5_steady*.csv`) maintain ratios around 2.28× and 1.66× for unindexed addressing at 63/64.

The common-PC branch control (`m5_common*.csv`) is confounded. Selecting the AND input via conditional arms before the second store changes predictor history or instruction grouping. Even when both arms compute the same early mask, changing branch direction can yield ratios around 2.12 or 0.47 depending on arm assignment. That result motivates the branchless image control.

The observations are consistent with costly speculation on the earlier store or an unresolved multi-match scenario. [US12288070B1](https://patents.google.com/patent/US12288070B1/en) discusses PC-linked zero-cycle loads and misprediction handling. [US9996348B2](https://patents.justia.com/patent/9996348) handles same-base register matching. [US20120059971A1](https://patents.google.com/patent/US20120059971A1/en) discusses multiple matching store entries. Neither a specific mechanism nor application-level speedup has been established.

## Incidence

`python3 -B m5_freq.py > frequency-repeat.csv` and `python3 -B m5_detail.py > detail-repeat.csv` regenerate the corresponding CSVs using the current local trace manifests. The score scripts read the frozen filenames. The model is the existing fixed speculative graph, with 114 recent stores alive at rename and full 8-byte coverage by the earlier store. The primary filter requires this earlier store's inputs available at nominal load issue, with a younger overlapping store whose address is more than three cycles late. The x86 Common sensitivity relies on inferred operand roles. ARM takes address regs from trace layout. No reported frequency is a measured hardware event.

| Source | Loads | Two overlaps, first exact 8B | Primary | Inputs-all timing primary |
| --- | ---: | ---: | ---: | ---: |
| AArch64, CBP members 0–2 | 4,667,316 | 202,406 | 5,269 | 32,986 |
| x86, 14 SPEC26 samples | 4,409,145 | 468,334 | 7,903 | 35,832 |

Of the ARM primary cases, 4,133 lie in media_2_0, with non-scalar terminal loads, indexed earlier stores and large dynamic gaps. The remaining 1,136 scalar loads include 920 with simple GPR stores and 177 of those within 64 instructions of both. None of those 177 shares the address base register of the earlier store. This is a major limitation for a broadly useful predictor. Further tests should identify the actual dependence on base matching and store encoding before projecting trace impact.

## Test isolating a silent earlier store

The first store writes the loaded recurrence value back unchanged to the target or a disjoint scratch slot 16 bytes away. The younger store's addresses and values and the final load's data stay identical. In `m5_silent.csv` and `m5_silent2.csv` at 63/64 alias, adding a load dependence reduces 9.72 to 4.38 ns short and 14.42 to 8.92 ns long with a target first store. Redirecting the first store reduces this differential to 4.41 vs 4.37 and 9.09 vs 8.92. This weakens the case for a one-store loop with repeated earlier instances. Use `m5_silent_gen.py`, build with the same options as above, run with default seed then 18603, score with `m5_silent_score.py` and both filenames.

## Distance and overlapping loads

The `m5_dist` probe inserts independent integer operations or one scratch store every four operations. At five hash rounds with 8 integer operations, the target older store takes about 14.4 ns and the redirected one 9.1 ns. An extra dead load immediately after that first store takes the same time when directed to a scratch address. Pointing it at base instead reduces the target case to 9.0 ns. No substantial penalty survives 96 independent instructions, or 64 with 1/4 scratch stores. Some short layouts are highly sensitive. These are conditional observations in synthetic loops.

In the independent width panel (`m5_help`, five hash rounds, eight ALU spacers), the same binary selects a dead helper pointer offset 0 or 24 by argument. With 8-byte integer old and final operations, redirecting the helper from +24 to +0 lowered the median from 14.42 to 9.01 ns for LDR X16, with a paired median ratio of 1.60 and lower quartile near 1.00. LDR XZR gave 1.58, LDR D2 1.01, LDR W16 1.00, PRFM 1.01 and an arithmetic sham 1.00. Misaligned +1 and +4 helpers did not produce the same stable effect. Floating-point endpoints were much more variable. This supports sensitivity to helper eligibility and data type. A confidence filter or consumed entry could both fit. [US12288070B1 claim 7](https://patents.google.com/patent/US12288070B1/en) describes training effects from a competing load.

Both probes use their `m5_{dist,help}_gen.py` files and the compiler flags above. Run dist with default seed then 9943 and help with default then 8311. Their score scripts accept both CSV filenames. Pipe dist scores to `m5_dist_panel.py` for a ratio table. The older-store redirect is valid in all exact-data comparisons. A 16-byte helper at offset 8 touches the redirected store and is excluded from load-width conclusions.

## Application reach and disposition

`python3 -B m5_armscope.py > scope-repeat.csv` replays the AArch64 graph with per-event overlap records. `m5_armscope_score.py` scores frozen `m5_armscope.csv`. The first and last register classes match for all 5,269 primary cases. Of those cases, 388 occur within 96 instructions. Excluding an intervening pre-candidate same-class load leaves 19. Requiring distinct store PCs leaves seven, all within 64 instructions of a single web_2_0 triple. Relaxing the three-cycle lag to any lag still yields seven under the 64-instruction cutoff. The scalar hot loop in `m5_int_sequence.csv` contains an earlier terminal load between two dynamic stores at the same PC. The media hot loop in `m5_media_sequence.csv` uses D endpoints at distances of ~185 instructions. These shapes differ from the strongest hardware probe. To regenerate the two selected sequences use `c++ -O3 -std=c++20 m5_shape.cc -lz -o m5_shape`, then run against the corresponding CBP int_2_0 and media_2_0 gzip files with terminal PCs fffff0d8f09c and ffff7fbe15e4 respectively. Output on stderr gives per-PC load and two-overlap counts.

See independent [memory agent tests](../memory/repeat_m5.sh), [out-parameter code](../memory/wait/outparam.cc), [motif validation](../memory/wait/motifs.cpp) and [PI experiments](../crossing/PROTOCOL.md). The compiler-level out-parameter motif is more plausible than the dominant ARM trace tuples. It needs direct application measurements. Freeze the current probe as an isolated host phenomenon with repeatable branchless timing effects and very weak coverage of the matched trace shape. No hardware identification, general speedup or architectural novelty claim.
