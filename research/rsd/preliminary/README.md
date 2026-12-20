# When does the faster branch predictor lose?

**Research recommendation · 19 December 2026**

Keep the goal of making programs finish faster through better branch prediction. Use the existing out-of-order RSD core as the first testbed. The most interesting observation is that changing its branch predictor changed when the processor learned to delay a load. That changed which predictor performed better on one sorting program.

**Question to test.** Can a change in branch prediction alter when an out-of-order core learns to make loads wait for stores, enough to reverse which branch predictor finishes first? If it can, which branches and loads account for the lost cycles, and can a low-cost policy avoid the slowdown?

## Five starting points

| Start here | What previous work established | What we should borrow |
|---|---|---|
| [Kwak and Jhon, 2007](https://doi.org/10.1016/j.micpro.2006.08.002) | Their gshare design adjusts history length per branch using data dependencies. | Treat per-branch length choice as prior work. |
| [Seznec and Michaud, TAGE, 2006](https://jilp.org/vol8/v8paper1.pdf) and [Ros, CBP 2025](https://webs.um.es/aros/papers/pdfs/aros-cbp25.pdf) | TAGE searches multiple history lengths. Ros revisits length spacing, selection and allocation. | Compare our two gshare settings to a compact multi-history predictor. Include its tags and metadata in the storage cost. |
| [Seznec, MICRO 2011, sections 4–5](https://www.cs.cmu.edu/~18742/papers/Seznec2011.pdf#page=5) | The timing of predictor training and the use of old counter values affect accuracy. | Separate the history used to select an entry from the value used to update that entry. |
| [Fu et al., 2026, sections 7–8](https://www.mdpi.com/2076-3417/16/16/8112) | A RISC-V gem5 study reports that predictor rankings by miss rate and throughput can differ. The authors suggest tracing individual events. | Identify which events account for a reversal and change those events in a controlled run. |
| [Kim and Ros, PHAST, HPCA 2024](https://webs.um.es/aros/papers/pdfs/sskim-hpca24.pdf) and [Mose et al., MASCOT, HPCA 2025](https://www.cl.cam.ac.uk/~tmj32/papers/docs/mose25-hpca.pdf) | Recent memory predictors use execution context to decide when loads depend on earlier stores. MASCOT also learns cases where they are independent. | Test whether the effect survives a more selective memory predictor. Simply feeding history into memory prediction is established work. |

## What the new experiment found

All tests used software simulation of the [same RSD revision](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32). Six and ten mean the number of active history bits in a 2,048-entry gshare predictor. Only the oldest four bits are masked. The stored history, prediction table size and speculation rules stay the same.

| Sorting test | Ten bits | Six bits | Change in cycles using six |
|---|---:|---:|---:|
| Single call, normal learning | 197,824 | 193,772 | −2.05% |
| 24 calls, normal learning | 5,100,604 | 5,196,710 | +1.88% |
| 24 calls, fixed memory table with entries 512 and 452 set | 4,713,153 | 4,656,883 | −1.19% |
| 24 calls, same fixed table plus entry 455 | 5,475,295 | 5,428,419 | −0.86% |

**Each row compares the same binary at two history settings.** The 24-call binary repeats one input without resetting the processor. Totals include startup and the loop wrapper. Each 24-call run retired 5,246,265 instructions. Negative values mean fewer cycles. See [all five fixed controls](memory.csv) and [cycles for each call](memory-windows.csv).

During normal learning over 24 calls, the six-bit version had 68,696 backend branch recoveries versus 71,575 for ten bits, yet took 96,106 more cycles. RSD counts multiple kinds of [branch recovery](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Recovery/RecoveryManager.sv#L252-L253). The count cannot establish conditional prediction accuracy.

The processor [records a conflict](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/MemoryDependencyPredictor.sv#L28-L36) by setting a table bit. [Its scheduler](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/WakeupLogic.sv#L139-L156) can then make a load wait on older stores. In this RSD revision the bit stays set until reset. Both versions learned the same three indices in the same order. The third, 455, was set during [call 8 with six bits](evidence/mdfirst6.txt) and [call 12 with ten](evidence/mdfirst10.txt). The slower calls began around those events.

Six bits won in all five fixed settings. Adding entry 455 to the same two-entry preset increased cycles substantially at both history lengths. The controls implicate memory scheduling in this example. They do not isolate the exact contribution of the timing of that single update. Other table entries also changed at different times. The repeated calls share state and are not independent samples.

## What would make a paper

1. **Explain the event.** Identify the first different branch prediction and trace it to load issue, store address availability, conflict detection, subsequent waits and cycles. Record whether each training event survives retirement. Force entry 455 at the same retired instruction in both runs, then swap its timing while leaving other learning active. Check whether the performance ranking follows the intervention.
2. **Test generality.** Use fresh inputs, varied code layouts, real programs and a second out-of-order implementation. Compare gshare and compact TAGE under matched costs. Compare RSD's persistent flag with aging or Store Sets. Separate startup from steady execution, and report conditional misses per thousand retired instructions, recovery events, load stalls and total cycles separately.
3. **Test a performance improvement only if the effect persists.** For branches where predictors disagree, evaluate whether measured downstream load delays improve the choice over accuracy alone and over a penalty-sensitive selector. Count the tracking, storage and latency cost. Evaluate once on held-out programs. If only RSD's permanent bit creates the effect, treat it as an implementation finding and drop the general claim.

The specific interaction is a candidate research contribution. This targeted literature review cannot establish priority. The control experiments use knowledge gained from the sorting result, so they provide evidence for a hypothesis and cannot measure a deployable predictor's benefit.

[Additional prior work and reproducibility notes](Methods.md)
