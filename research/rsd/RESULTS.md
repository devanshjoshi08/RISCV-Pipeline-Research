# RSD research record · 20 December 2026

This record covers R0 through E11. See the [decision record](DECISION.md) for E12 to E17, including the single-prediction test and comparisons with a conventional tournament predictor.

**Decision.** Retire the proposed filter as a general performance optimization. Keep the single-entry experiment as a reproducible example of how scheduling can reverse a branch predictor comparison. The research goal remains faster out-of-order RISC-V through branch prediction. No novelty or publication claim.

## What happened on the original sort

A branch predictor guesses which instruction the processor should fetch next. A memory dependence predictor guesses whether a load should wait for older stores. The connection in this case is that fetching the wrong instructions can teach RSD to delay future loads, even after it throws away those instructions.

1. **Reproduce.** [R0](audit/README.md) rebuilt pinned RSD. Six CSVs covering 60 simulations and 696 call windows matched byte for byte. In the same 24-call sort with 5,246,265 retired instructions, six active gshare history bits incurred fewer backend branch recoveries than ten (68,696 vs 71,575) but took 96,106 more cycles. Backend recovery counts do not measure conditional-branch accuracy.
2. **Move one write.** The two settings set the same three load-wait flags. They set entry 455 four calls apart. [E1](audit/E1.md) controlled when that flag was set, leaving the others adaptive. [E6](experiments/E6/summary.csv) refined the treatment using the retired instruction counts observed in R0. Six bits won when the activation point matched. At each setting's own threshold, injection occurred one clock before the original write with identical total cycles. Other two write edges were unchanged within each history. These post hoc thresholds are diagnostic.
3. **Trace the cause.** In [E7](audit/E7.md), branch 0x1718 resolved against a taken prediction. A store and younger load accessed the same word. The branch recovery discarded both while the pending training write still set entry 455. The effect persists in this one-bit table until reset. Other conflicts had surviving stores. The trace does not identify every stall or the earliest branch decision that differed between runs.

| Activation of entry 455 | Six-bit cycles | Ten-bit cycles | Six minus ten |
|---|---:|---:|---:|
| Native | 5,196,710 | 5,100,604 | +96,106 |
| Both at 1,531,667 retired | 5,196,710 | 5,240,676 | −43,966 |
| Both at 2,449,778 retired | 5,063,777 | 5,100,604 | −36,827 |
| Suppressed throughout | 4,649,231 | 4,699,000 | −49,769 |

## Attempts to disprove generality

- [E2](workloads/README.md) tested five Embench-IoT programs. None reversed the six-versus-ten ranking with memory prediction held empty. On huffbench suppressing entry 581 alone saved 809 cycles for six bits. Suppressing 424 saved zero. These interventions were selected after looking at the traces.
- E3 and E4 introduced periodic flag clearing and stronger branch controls. Rotating through the table once per 65,536 cycles, skipping occupied write slots, removed the sort reversal. [E5](experiments/E5/summary.csv) changed the original input seed four times. With native learning six bits lost twice, by 284,419 and 372 cycles, and won twice, by 98,667 and 379,212 cycles. With clearing six bits won all four. These are four variants of one algorithm.
- [E8](audit/e8.md) tried a small RTL change. It checks whether a concurrent branch redirect discards the store that triggered the pending write. It leaves memory checks and recovery active. The [standalone patch](experiments/redirect.patch) matched the instrumented ten-bit case for [all six images](logs/standalone.log). It misses later squashes. On sort, six-bit filtering saved 12.28% versus its own baseline. PC-only was faster at 4,424,534 cycles versus 4,558,652. The corrected tagged control saw zero benefit. Blindly suppressing all simultaneous updates slowed tagged sort by 3,122 cycles.
- [E9](audit/verified-e9.txt) added three code offsets for every external program. Across original and shifted layouts, the filter produced **3 wins, 56 ties and 1 loss** against its corresponding baseline. All differences came from sglib-combined. Only one case beat the fastest ungated predictor, saving 162 cycles (0.049%) at offset 256 with the tagged model. Ten-bit filtering at the same offset cost 843 cycles. Across all 20 images, six-bit, ten-bit and tagged cycle changes were −0.03884%, +0.01060% and −0.00246% respectively, using geometric means. Layouts share inputs and are correlated.
- Layout itself mattered. For ten-bit matmult-int, a four-byte shift reduced cycles from 260,694 to 239,189 at 294,636 identical retired instructions. Backend recoveries differed by three and neither case had a memory recovery. Cache counts and control recovery totals alone cannot explain the timing. Fetch alignment, cache placement and issue timing need separate tests. Comparisons always pair the same binary.

## Comparator limitations

PC-only masks the gshare history to zero. The simplified tagged model uses a 512-entry base and three 128-entry tagged tables with 2, 5 and 10 bits of history. Both control families have 4,096 nominal direction-table bits. The tagged model recomputes providers at resolution, supports concurrent updates and charges no extra lookup time. It is an optimistic control, without full TAGE functionality or a timing or area evaluation. The first tagged code trained only conditionals while predicting all BTB hits. **Exclude tagged rows in E3 and E4.** [Corrected results](experiments/corrected/summary.csv) train on all branch results. [Control review](literature/control-review.md) explains remaining differences.

The evidence covers small RV32 images from reset with bundled inputs. Validate a broader workload mix and another core or dependence predictor before generalizing. Codex and parallel Codex agents designed tests, generated code, analyzed outputs and audited the measurements. Separate checks within this session do not constitute external replication. No human authorship or independent lab review is implied.

## Branch predictor follow-up

**E10.** RSD records the branch type in the branch target buffer (BTB). The stock direction table can predict fall-through on a jump hit. Mode 1 takes nonconditional hits. Mode 2 additionally restricts direction-table training to conditionals. The last-target prediction and return handling remain in place. Restricting training changes queue pressure and interference. We compared four direction predictors, three modes and 20 images in [240 simulations](experiments/jump.csv), including 80 matched reruns.

- For ten-bit gshare, mode 1 reduced decode flushes by 41.31% but cycles by only 0.202% (5 wins, 11 ties, 4 losses). Mode 2 reduced decode flushes by 41.25% while cycles increased 0.181%. Decode flushes include several types of correction. Do not assign a fixed cycle cost to them.
- Under stock handling, the optimistic tagged predictor used 4.82% fewer cycles than ten-bit gshare but lost 10 of 20 comparisons. The main gains came from sglib-combined (18.10%) and huffbench (5.85%). It lost on average in edn, matmult-int and statemate. The gap on sglib-combined persisted under mode 1 (17.20%) and mode 2 (17.88%). Jump handling alone does not explain it. [Full comparisons](audit/jump_analysis.txt).

**E11.** A source audit identified a second-slot history update after a first-slot unconditional taken prediction. The [diagnostic](experiments/lanes.py) counts valid pairs before and after excluding same-edge execution repairs. It suppresses only that history shift and keeps the direction outputs intact. The 80 runs compare ten-bit gshare with stock and mode 2 jump handling, with and without suppression.

| Handling | Original shifts changing history | Fewer cycles / equal / more cycles | Geometric mean cycle change |
|---|---:|---:|---:|
| Stock | 3,150 | 5 / 14 / 1 | −0.0623% |
| Mode 2 | 5,169 | 5 / 14 / 1 | −0.2433% |

These are events across 20 original trajectories per row. They can occur on speculative paths and do not count changes in subsequent predictions. Gains depend heavily on sglib-combined. Under mode 2, that kernel improved on all four layouts, but huffbench at offset 4 lost 1,114 cycles. [Every paired result](audit/lane_analysis.txt) and [the measurements](experiments/lane.csv) are archived. Use the mask as a control. Its limited effect and existing designs that mask speculative history argue against a standalone proposal.
