# Branch eligibility with execution feedback

Frozen first pass at 09:39 UTC. In [fixed-delay experiments](../visibility/PLAN.md) selective TAGE training helps when a BTB miss only reveals taken labels. Now replace the artificial target buffer with the actual DPC4 direct, return and indirect structures plus the original perceptron on nonconditionals. Keep the guarded register scheduler. No data prefetch in the initial run. The direct buffer indexes and tags after dropping the low two bits, so targets and always-taken overrides can alias on x86. Record those events. Use the nonzero target result as the visibility mask and the forced-taken bit as a hard override. A missing conditional target predicts fall-through, even if the alternative statistical predictor would say taken. A separate hit-speculating baseline can expose target/direction penalty effects.

Build from the same older reference as visibility. No loop-table predictions or loop-table updates. Global history takes all taken controls only. Local SC updates on every conditional target hit or missing taken branch, regardless of training. Initially update after each such control, without fetch grouping. Chronological feedback waits for execution +2 cycles and accepts at most one update per cycle. Train immediately on the first 500k dynamic instruction IDs, force fast-warmup fetch groups to stop on taken conditionals regardless of the predictor, measure the following 1M. Validate every timing and invariant against ordinal logs. The feedback experiment models unlimited saved metadata and read ports before charging for reconstruction. No wrong path, no power or prediction latency claims.

Use Bravo, Merced, Tango and Arizona from the first Google panel. Include an easy negative control and keep all four results. Compare both learners on hits plus missing taken, hits only, TAGE-only learning on missing taken, and training the small base counter alone on missing taken. Hidden-NT base feedback and full labels are cost and accuracy controls. Test fixed training slots against the variable traffic experiment if warranted. A schedule benefit worth further testing must be distinct from fewer writes, target penalties and warmup artifacts.

## Short table test at 09:51 UTC

The independent NG lane reports a gain using only the shortest tagged pair at recovery. On this older reference bank 1 is disabled and bank 2 is the first active one. It has 6-bit history, 10-bit tags, 11-bit row and a selection among 10 physical banks. Compute the index and tag using just the correct-path low six path bits and the last six global bits (folded width exceeds length). Assert exact table indices and tags against a full TAGE lookup in a diagnostic separate process. Update a matching counter. Otherwise replace only an entry with usefulness zero and insert a weak taken outcome. No SC query or base update. This does not supply a full-queue design. Charge the additional access and test against the hit-only learner, dual recovery, full TAGE recovery, forced-taken or incremented base and weak-taken reset. Measure the last-member panel as a secondary test after initial exploration. These cases have already influenced the work.

### Mid-interval schedule check at 09:55 UTC

The four older-reference timing pilots justify one broader paired check on the 12 last-member traces already evaluated at fixed delay. Freeze a new phase at IDs [2M, 3.5M), following 2M immediate-update warmup. Use hit-only (1), single shortest tagged row on missing taken (9) and a high-cost all-label comparator (4). Compare hit errors, total conditional and other redirects, context and suffix pressure, cycle and IPC differences, and equal-weight log IPC with one cohort for the three Sierra variants. Hold simulator configuration and all target decisions fixed, allow schedule to change. No deliberate selection by first-panel signs. None of these families is an untouched workload. This screen assumes the 12 recovery bits can be obtained, one update can be serviced per cycle, and no port conflict extends fetch.

## Four-window observations

The [trial archive](pilot.csv) reports the DPC4 correct-path scheduling outcome. [Summary](summary.txt) and [direct comparisons](compare.txt). Relative to both-recovery mode 0, split mode 2 saves 693 visible errors and gains 0.217% geomean IPC. Relative to hits-only mode 1, it saves 1,316 and gains 0.534%. Against mode 4 training every actual outcome and giving it the necessary metadata while preserving the same forecasts on a missing target, mode 2 loses 400 errors but gets +0.036% IPC, two wins. It requires up to 164 full diagnostic histories outstanding versus 314 for all labels. Charging even skipped updates one service slot changes some cycle totals but preserves the positive sign versus modes 0 and 1. Tag-only calculation avoids evaluating the statistical corrector at a missing-T update. Recomputing the whole predictor and discarding the score reproduces all six Tango hashes and counts for this arm. The extra mode 7 permits direction forecasts even without a target. This changes the resolution stage for missing-target T outcomes, with costs on silent NTs.

The abbreviated update (9) gains 0.452% vs hits-only and 0.044% vs just updating the bimodal counter, but loses 0.046% vs full-label and 0.082% vs updating all TAGE banks on recovery. Only one of four cases beats the bimodal-only control in cycles. Extra negative feedback to the base (10) does not improve those results. The [independent replay](../interactions/eligibility/checkpoint.md) checks every condition, update and visibility event for the original Tango policies. It verifies 12-bit suffix reconstruction on both abbreviated arms. Up to five such updates awaited service simultaneously on Tango. Capacity pressure, port conflicts and a 1,770-cycle worst delay need explicit modeling. No wrong-path simulation.

**Mask caveat.** The hidden field means target absent and outcome NT, not an absence of feedback in the entire machine. The direct buffer drops the low two IP bits. In Tango 63 absent-target NTs have a forced taken direction and cause a redirect. All 114 wrong visible taken targets are aliases. Other modules see the original branch stream including indirect direction history. In controlled alternate Tango replays with fixed timing, 351–385 errors are saved across different visibility, tag and update interpretations vs 372 at fixed policy-0 times. This is a direction comparison only. The blocked_btb field counts missing-target redirects, not only missed taken. Unfinished updates at simulator shutdown remain pending. Only detailed-window events count towards short_total. Suffix storage in the simulator is diagnostic, not a committed hardware design.

### Replay commands

After [visibility](../visibility/PLAN.md), [monitoring](../correction/RESULTS.md) and [bounded Berti objects](../valid/README.md), from the research directory. Both builds use the same execution driver. The patch selects the compact callback for comparison while preserving the original driver source hash. Warmup fetch breaks are normalized for conditional branches in these experiments.

```sh
python3 -B eligible/link.py
python3 -B eligible/run.py --jobs 2
python3 -B eligible/run.py --tag verify --cases tango --modes 8
python3 -B eligible/run.py --tag reserved --modes 0 1 2 3 --reserve
python3 -B eligible/run.py --tag early --modes 7
python3 -B eligible/link.py bridge short
python3 -B eligible/run.py --tag short --compact --check --modes 9 10 --jobs 2
python3 -B eligible/report.py pilot reserved >eligible/summary.txt
python3 -B eligible/compare.py >eligible/compare.txt
python3 -B eligible/run.py --tag later --last --compact --start 2000000 --n 1500000 --modes 1 9 4 --cases arizona bravo charlie delta merced sierra.a.3 sierra.a.4 sierra.a.6 tahoe tango whiskey yankee
python3 -B eligible/compare.py later
```

## Later windows and fixed-decision phase test · 10:19 UTC

Each 1.5M-instruction detailed window follows a 2M-instruction warmup. On 12 last Google members (nine plus three Sierra variants), the short update saves 1,682 visible and 1,680 total errors vs hits-only. Equal-window geomean IPC rises 0.2533% (10/12 positive), or 0.2773% with equal weight per first-name group. Against full-label training the same arm makes 683 additional errors and gains 0.0304%, with five wins. The latter drops to −0.0185% removing one window. At most six short packets were pending. [Results](detailed.txt). Names, code and prefixes are correlated with earlier tests. This is additional timing on previously screened families.

Large timing differences at low net error changes prompted a [fixed-direction experiment](phase_summary.csv) on two **post-selected** cases. Replay all issued directions including warmup at unchanged targets, hold conditional warmup fetch stops at the actual taken bit, and advance the first DRAM refresh by 0, ¼, ½, or ¾ of one period. Subsequent intervals remain fixed. Baseline and change match their original full ROI and redirect hashes at zero. No replayer fallback or changes in final total errors under any phase.

| Window | Decisions changed | Fixed / harmed | Cycles saved at the four offsets |
|---|---:|---:|---|
| Delta | 22 | 13 / 9 | 8688, 2423, 0, 2473 |
| Charlie | 642 | 309 / 333 | 6878, 190, −554, 515 |

On Delta with the original phase, summed conditional redirect block durations fall only 99 cycles. DRAM read row conflicts drop by 129. At ½ period they rise by 116 despite no net cycle change. Overlap and queuing prevent attributing the timing difference to one counter. This tests sensitivity conditional on the same decisions. Feedback-sensitive reruns could change those decisions. Do not treat any phase as canonical or extrapolate this two-case timing spread to all applications. Timing and port-cost uncertainty preclude a performance claim. A rebuilt abbreviated callback and both linked executables match the archived hashes byte-for-byte after keeping the source basename in the scratch directory.

```sh
python3 -B eligible/compare.py later >eligible/detailed.txt
python3 -B eligible/rebuild.py
python3 -B eligible/phase.py
python3 -B eligible/paired.py >eligible/phase_summary.csv
```
