# What can be learned from a missing branch?

At 09:31 UTC the NG lane sees a gain on server and cloud workloads when TAGE trains immediately after a missing taken branch and SC learns only from BTB hits. The visible set of target misses contains no negative labels. A highly shared additive model might overlearn the positive prior or suppress useful TAGE allocation on this subset. The apparent gain might also be from broad reduction of pollution, a choice of history, a predictor peculiarity, or a replacement-path accident.

Test an independently coded fetch mask and the older CBP-2016 192 KB TAGE-SC-L implementation. Disable loop overrides and loop table changes to separate update timing from loop repair. Use fixed conditional event randomness, then native draws. Initially measure correct-path direction errors on the **same hit sites**. Also report the unavoidable missing taken count, and check counts against NG. Train in order after 64 dynamic instructions, drain on a direction miss or an uncovered taken conditional. No new lookups on uncovered branches in the main arms. Allow time to reconstruct state on a recovery before advancing the histories. No implied latency or integrated performance result.

Compare learning every observed outcome, learning both components on hits only, restricting SC to hits while TAGE learns on all recoveries, base only on recoveries, allowing SC to train but excluding its answer from allocation on recovery, SC only after a valid TAGE provider, and an instrumentation-heavy all-label reference. Check both control-by-control and simple aligned-packet histories. Treat architecture thresholds, BTB capacity and alias assumptions as unverified. Compare a prior non-taken flag before interpreting novelty.

## Transfer definition at 09:38 UTC

Select the lexicographically last member of all 12 Google families in the DPC4 manifest (all differ from earlier first members). Retain 24 MiB per member and use at most 6,000,000 complete instructions plus lookahead. Separate phase replication within an existing family from workload generalization. For the older reference, freeze comparisons prior to inspecting these members. Main endpoints are hits-only vs all observable training vs hit-only SC, at 4096 and 16384 four-way entries and 64 instructions with packed history. Include warm/cold base initialization, PC-only hidden NT feedback and all labels as controls for the 4096-entry panel. Check transfer at native randomness. Use families without promising first-member effects as well as the selected pilots. Treat Sierra variants as related. No generalization beyond this input source.

## Findings, older reference

[First panel](summary.txt), [training variants](server_summary.txt), [initialization checks](controls.txt), [last-member tests](last_summary.txt). The 26 Google and server windows have 4,150,918 conditional hits and 129,668 missing taken targets in 59.80M measured instructions. Restricting the statistical corrector to hits reduces direction errors from 140,832 to 134,783 (24/26) vs training both learners on every recovery, or 141,115 to 134,783 (22/26) vs hits-only. A base-only recovery comparator gives 137,722. Granting full prediction-time metadata and training on every hidden fall-through gets 132,184, marginally better than 132,236 using small counter updates for these outcomes and keeping SC hit-only. Only 2,029 of the 4,005 + 2,029 error improvement vs both come from the 30 nonpilot x86 windows including SPEC26. All 40 were studied on the other predictor. Fixed-delay outcomes do not establish performance.

In the distinct last Google members at 4096 entries, the 47.41M measured instructions contain 3,982,075 hits and 73,845 missing taken targets. Under event-indexed randomness the paired policy saves 6,606 vs both-recovery and 4,680 vs hits-only, while losing 2,542 to all-label. Native randomness confirms all three signs. At 16384 entries it saves 7,093 vs both and 5,663 vs hits, loses 2,312 to all-label. The cheaper base-only trick on hidden negatives is 148 errors behind full accounting at 4K and 147 ahead at 16K. Strongly initializing all base entries to fall-through shrinks the 4K split vs all gap from 2,542 to 348. The benefit from augmenting the split with hidden negatives depends substantially on initialization. A separately tested [newer reference](../branches/hidden_freeze.md) reverses the all-label ranking. No universal winner. The custom shared hash and the older predictor's cold state are choices of model. Closest [prior hardware and papers](../literature/hidden.md). Proceed to [execution feedback](../eligible/PLAN.md).

### Interpretation and limitations

* The predictor is built from the [pinned reference](../stability/README.md). Each raw byte PC is shifted left two for prediction, full target buffer tags use the original byte PC. All controls compete in one 4-way full-tag set indexed by a mixed PC. Immediate correct-path insertion and promotion on taken only. A missing not-taken conditional is hidden. A missing taken conditional gets a forced redirect. Issued direction errors count only on visible conditional hits. Target correctness and wrong-path energy are outside this screen.
* The main trials predict from one history per aligned 32B control group terminated by taken. Update global history on taken and local history for the final visible conditional if the last visible control is conditional. No unobserved not-taken affects histories. We do not know the not-taken target, so no IMLI loop reset in these trials. Delay is 64 dynamic macros, truncated by an observed conditional error. Random draws use the original instruction ordinal and site unless rng=0. Recompute at update as in the original reference. The first third is warmup.
* The paired policy is named **split**, with TAGE learning hits and missed taken while SC learns hits. Split still calculates SC at recovery and can suppress TAGE allocation. **split_alloc** removes this suppression for missed T. **split_gate** removes it everywhere. **base** updates only the base for missed T. **hits** trains both only on hits. **both** adds both on recovered taken. **all** additionally allows full training on hidden negatives through an idealized prediction-time history without changing visible history. **flag** predicts taken until first negative in that allocation. **provider** restricts SC training to hits with a tagged predictor and uses the original selection rule. This is only inspired by XiangShan. The raw TAGE error column includes bypassed outcomes and is diagnostic.
* The extension supports hidden NT base updates (**pc_hidden** on top of split), late regeneration from current history (**late_all**, **late_tag**), and reset-state controls (**strong**, **invalid**). Initialization asserts check the state after setup because a constructor-only override had no effect. The first experimental extra run masked hidden updates under pc_hits accidentally. Counts exposed the mistake. The corrected pc_hits result is archived. Superseded diagnostic versions are local scratch only.

### Replay

Use [input setup](../inputs/README.md), first three edge censuses and the last-member census. Export CBP_SRC as described under [stability](../stability/README.md). Original panels check every hit, hidden, target and conditional count against [the independent NG record](../branches/hidden-summary-X.csv). Each arm must share coverage and visible history hashes. From research_20261223, in a clean copy, run the following commands.

```sh
python3 -B visibility/build.py
python3 -B visibility/run.py --jobs 2
python3 -B visibility/run.py --subset transfer --tag transfer --modes 0 1 2 3 4 6 7 9 12 13
python3 -B visibility/report.py >visibility/summary.txt
python3 -B visibility/extra.py
python3 -B visibility/run.py --ext --modes 0 1 2 3 7 $(seq 14 27) --subset focus --tag extra --jobs 2
for x in strong invalid; do
  python3 -B visibility/run.py --ext --$x --modes 0 1 2 7 14 16 24 26 --subset focus --tag "$x" --jobs 2
done
python3 -B visibility/report.py extra strong invalid >visibility/controls.txt
python3 -B visibility/run.py --ext --modes 0 1 2 3 7 14 16 20 22 24 26 --subset server --tag server
python3 -B visibility/report.py server >visibility/server_summary.txt
python3 -B visibility/run.py --ext --subset last --modes 0 1 2 3 6 7 14 24 --tag last
python3 -B visibility/run.py --ext --subset last --modes 0 1 2 7 14 --strong --tag last_strong
python3 -B visibility/run.py --ext --subset last --modes 0 1 2 7 14 --rng 0 --tag last_native
python3 -B visibility/run.py --ext --subset last --modes 0 1 2 3 7 14 --entries 16384 --tag last16
python3 -B visibility/report.py last last_strong last_native last16 >visibility/last_summary.txt
```

## Single-row recovery

[Secondary experiment](short.txt) using the [shortest active row](../eligible/seed.hh), 4096-entry BTB and older 2016 predictor. Reconstruct TAGE bank 2 with low 6 global and path bits. One physical row read. On a match increment its signed counter. Otherwise, seed a weak positive entry exactly when the current line has usefulness zero. No BIM update, no SC or long-table query. The optional diagnostic full read only asserts address identity. No claims of a free port.

On the later panel the one-row arm saved 4,470 direction errors relative to hits-only in 11/12 windows, compared with 4,680 using the full TAGE update and 2,261 updating only the base. A history-zero placebo loses 529, and incrementing existing matches alone saves 83. A forced base direction saves 179. Under a weak taken initial prior the hit-only baseline improves from 124,136 to 121,439 errors. The full TAGE intervention now loses 586 against hits-only, whereas a single-row seed still saves 1,697, positive on 12/12. This arm's absolute error counts are 119,666 and 119,742, vs 116,914 with original reset and full-label training. One row is much cheaper on the 73,845 recovery events. This is an empirical screening difference, not an IPC or energy measurement. The alloc_req column in these additional one-row arms counts installed entries. Ordinary TAGE arms count high-level allocation requests that can yield more or fewer than one insert.

```sh
python3 -B visibility/check.py
python3 -B visibility/seeds.py build
CHECK_TAG=1 python3 -B visibility/seeds.py --tag quick --subset focus --modes 0 1 2 3 7 14 15 16 17 18 19 20
CHECK_TAG=1 python3 -B visibility/seeds.py --tag latest --subset last --modes 0 1 2 3 7 14 16 17 18 19 20
WEAK_T=1 python3 -B visibility/seeds.py --tag latest_weak --subset last --modes 0 1 2 3 7 14 16 18
python3 -B visibility/short_report.py >visibility/short.txt
```
