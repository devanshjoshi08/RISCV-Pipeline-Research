# A branch predictor ranking that depends on one learned wait bit

**The evidence supports a counterexample on one RSD execution.** On
`gsm_dec`, compact TAGE with period-12 history (P12) makes fewer
conditional direction errors than its raw-history counterpart yet takes
more cycles under native memory learning. Applying either of two common
policies to memory-dependence table (MDT) index 14 reverses the cycle
ordering. The strongest evidence is the crossed intervention. The
broader observation that prediction accuracy and runtime can disagree
has direct precedents.

## What was changed

Each [native run](../../transfer/rtl/rtltransfer.csv) and
[intervention](gsm.csv) retires 1,146,004 instructions including 212,186
conditional branches. Both use ordinary direction updates. The percentage
is 100 × (P12 cycles / raw cycles − 1) within each row.

| Memory learning policy | Raw cycles | P12 cycles | Change | Raw / P12 direction misses |
|---|---:|---:|---:|---:|
| Native | 877,686 | 889,103 | +1.30% | 4,145 / 799 |
| Suppress index 14 | 877,686 | 826,217 | −5.86% | 4,145 / 832 |
| Inject index 14 at 536,517 commits | 938,123 | 888,831 | −5.25% | 4,164 / 798 |
| Suppress unused index 15 | 877,686 | 889,103 | +1.30% | 4,145 / 799 |
| Rotating clear, native writes | 884,745 | 830,281 | −6.16% | 4,147 / 852 |

Only P12 sets 14 natively in this compact pair. The [test](run.sh)
blocks ordinary writes there during injection. The other entries can
still learn. Relative to suppression, injection costs **60,437 raw
cycles and 62,614 P12 cycles**. Thus even comparable costs in both
arms can overwhelm the roughly 50,000-cycle advantage under equal
policies when only one arm learns the bit. The difference of those
costs is 2,177 cycles. The evidence does not require exceptional
sensitivity of P12 to the bit.

The common intervention fixes the retired-instruction coordinate.
The injected P12 write occurs at cycle 394,283, eight clocks before
the native 394,291. P12 then finishes 272 cycles earlier than native.
The controlled comparison therefore leaves some timing differences.
The [event audit](check.py) and [native divergence study](divergence.md)
also show why final MDT contents alone are insufficient. Index 737 is
already written one commit apart in the native compact pair. The
rotating clear changes the whole table and serves as a separate
sensitivity test.

## Closest published evidence

| Prior result | Consequence for this comparison |
|---|---|
| [Fu et al., 2026, §6.2 and Fig. 9](https://www.mdpi.com/2076-3417/16/16/8112) report that the lowest branch miss rate can lose on IPC in RISC-V gem5 O3. On GAPBS triangle counting, Local L7 has lower miss rate than Tournament L7 but loses on throughput. [Eyerman et al., Characterizing the Branch Misprediction Penalty](https://jes.ece.wisc.edu/papers/Eyerman_ISPASS.pdf#page=1) relate the cost of misses to other dynamic events. | The sign disagreement alone has little novelty. A constant cycles-per-miss conversion would obscure changes to the schedule and future learning. Neither aggregate comparison isolates an MDT entry. |
| [Kim and Ros, PHAST, HPCA 2024, §IV.A.1](https://webs.um.es/aros/papers/pdfs/sskim-hpca24.pdf#page=6) compare training at conflict detection with training at commit under lazy squash. Early training can record dependencies absent from the eventual execution. PHAST favors commit, most comparators favor early learning, and NoSQ changes little. | This is the closest published precedent for the learning mechanism. An earlier redirect could invalidate a training pair. A surviving pair whose issue order changes could also trigger the write. The GSM intervention does not distinguish these origins. |
| [Chrysos and Emer, Store Sets, ISCA 1998, pp. 9–10](https://people.csail.mit.edu/emer/media/papers/1990s/1998/1998.06.isca.storesets.pdf#page=9) evaluate cyclic invalidation and confidence counters for stale associations. [RSD’s predictor RTL](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/MemoryDependencyPredictor.sv#L25-L36) retains a learned wait bit until reset. | The long-lived cost is especially plausible in RSD. A table index can cover several PCs. The work does not establish the same magnitude, or even the same sign, in a selective or aging predictor. |
| [Lundqvist and Stenström, RTSS 1999](https://tlundqvist.org/Publications/anomalies-rtss99/anomalies-rtss99.pdf) show that a cache hit can take longer overall than a miss on a dynamically scheduled processor. [Reineke et al., WCET 2006, Fig. 2](https://www.rw.cdl.uni-saarland.de/people/reineke/private/publications/TimingAnomaliesWCET06.pdf#page=2) exhibit a speculation anomaly in which faster fetching permits more wrong-path cache damage. | Local acceleration need not improve completion time. Comparing two predictors changes many events, so the GSM ranking alone does not identify a single correctly predicted branch that slowed execution or prove a formal worst-case timing anomaly. |
| [Godala et al., Correct Wrong Path, Figs. 3–5](https://webs.um.es/aros/papers/pdfs/brgodala-cal25.pdf#page=3) show both useful and harmful speculative cache effects. | Cache state can help cause the triggering schedule and can change downstream of the intervention. A matched image and similar miss counts leave event order and overlap unresolved. |

The closest **internal** precedent is the [RSD gshare sort experiment](../../../RESULTS.md).
Both histories learned index 455 at different times. Matching its
activation reversed the cycle ranking. That study counted branch
recoveries and [traced a discarded pair](../../../audit/E7.md).
GSM adds measured direction errors, a different workload and predictor,
and one-sided native activation. The discarded-pair diagnosis belongs
to the sort until an event trace independently establishes it for GSM.

## Evaluation boundary

[Alameldeen and Wood, HPCA 2003](https://research.cs.wisc.edu/multifacet/papers/hpca03_variability.pdf)
demonstrate that timing perturbations can alter architectural conclusions
in multithreaded simulation. Their sampling problem differs from a
deterministic single-thread run. [Mytkowicz et al., ASPLOS 2009, §7](https://web.eecs.umich.edu/~weimerw/2022-481F/readings/producing-wrong-data.pdf#page=9)
show how setup and layout choices can bias measured rankings. For RSD,
retain the native score, test matched inputs and code layouts, and treat
repeated identical replays as reproducibility checks. A second loop
predictor on this same input is a design sensitivity check. The index
and threshold were selected after observing the execution.

The [plan](PLAN.md) tests a causal effect of the index policy on this
pair. Subsequent diagnostic logging identifies the conflicting store
and load and their recovery. The first instruction delayed by the new
bit and the full schedule of waiting operations remain unmeasured.
A targeted search of primary
papers on prediction cost, timing anomalies, wrong-path effects, memory
training and simulation bias found no exact external counterpart to
this two-arm suppression and injection test. That result leaves priority
open.
