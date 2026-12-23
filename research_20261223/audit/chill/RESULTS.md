# Independent M5 class wait challenge

An Apple M5, two user threads, one outstanding entry, C++20 ordinary release/acquire server and chained table successor loads. See PLAN.md. The client names refer to the original [mix experiment](../../hinge/mix.cc). Here a sample is elapsed time for 1,536 checked round trips after 256 warmups, with no per-request timer. Three new pure training seeds and four held-out mixed seeds, twelve trials per mixed seed, regenerated traffic per trial, and the same event list for every method in a trial. No pinning or counter attribution.

Online class delay moves +5 after a failed first poll and −1 after success. The selected static table, called oracleGrid in the logs, uses only training samples. Nominal delays derived from the earlier pure 79411 class run were [29,37], [34,52], [38,61], [56,103] for respective traversal lengths 24,44,56,112 and the small and large classes. The minimum-median pure timing grid selected [29,37], [33,53], [37,61], [55,102]. The warm freeze arm adapted the nominal values for 256 warmup events then used the per-class average over the last 128. The blind arm uses one state, prior uses the previous request class, and sham alternates indices. The requester already knows the table class. Every response contributes to a checked sum and drives the next lookup. Inspection of waiter.s confirms STLR, four dependent MUL per delay unit, two EOR into the response address, and LDAPR polling in both online and static clients. A static lookup has no per-response update. The comparison is operational and does not isolate the cost of that update.

### Primary results

Durations are medians across trial and seed within each workload and length, then equal-weight geometric ratios over 16 conditions. A ratio above one favors the continuously adapting class policy.

| Comparison time divided by online class | Usual labels | Labels swapped halfway |
|---|---:|---:|
| Best among plain, yield, exponential and WFE | 1.118 | 1.116 |
| Blind | 1.085 | 1.082 |
| Previous-class proxy | 1.056 | 1.051 |
| Static nominal | 0.980 | 1.109 |
| Static training grid | 0.972 | 1.106 |
| Warm freeze | 0.974 | 1.120 |

The reported benefit versus polling and blind adaptation replicates. With stable labels all static and frozen controls beat ongoing adaptation in all 16 median cells. Selection on pilot wall time can avoid a sharp penalty near a poll-delay threshold. For example with 44 small-table steps the pilot median was 141.48 ns at a delay of 31 and 113.92 ns at 33. These are machine-specific observations, with no direct measurement of transaction timing or coherence state.

The label swap was a subsequent adversarial sensitivity. It changes only the class annotation after 768 measured requests, preserving the generated table and traffic seeds. The ongoing policy survives while fixed calibration becomes stale. This does not establish prevalence of such a regime change. The second client executable has a 12-byte code placement difference, so interpret controls within each binary. The stable-only filter checks the low 20 bits of TPIDR_EL0, interpreted via [XNU machine_machdep.h](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/arm64/machine_machdep.h). It retained 8,878/9,216 primary and 8,931/9,216 swap samples, with corresponding ratios 0.972 and 1.106 for the trained static control. Endpoint checks cannot detect a migration away and back.

### Reproduction

Use python3 -B generate.py to regenerate waiter.cc after validating the frozen source. Compile waiter.cc and reversal.cc with clang++ -std=c++20 -O3 -mcpu=native -Wall -Wextra -Werror each to its matching basename. Add -S for the assembly listing. Run python3 -B train.py for pure selection and mixed curves. Preserve existing CSV evidence before rerunning. For each seed 474021, 773321, 578912 and 150865, invoke ./reversal SEED 12 29 37 33 53 37 61 55 102, substituting the numeric seed and saving to revSEED.csv. For an entirely new calibration, replace both ordinary and swap tables together using train.py output. Use python3 -B score.py and python3 -B reverse_score.py. Original receipts, timing logs and raw CSVs accompany this note.
