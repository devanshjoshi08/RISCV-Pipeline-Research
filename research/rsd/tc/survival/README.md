# Close the encoding investigation

**Deprioritize history refinement.** All 15 short-bank configuration and retention combinations increased direction errors on the measured streams. The [earlier proof](../cross/inverse/README.md), [68-program study](../cross/results.html), [physical results](../cross/layout/README.md) and all adverse cases are preserved. The new tests reveal no compelling case to implement an eviction-based extension.

[Plan](PLAN.md) · [Single slot](SLOT.md) · [Follow-up on repeated uses](RECURRENCE.md) · [Independent replay](audit/README.md) · [Integration and prior art](retention.md) · [Run ledger](ledger.csv)

## What we measured

We replayed the six longer SoomRV programs with guarded exit-only loop prediction and five key choices. The first pass records every short allocation and each serviced prediction's original lookup time. A second pass records even loop selections that agree with TAGE. On exit, the loop predictor supplies 19,167 directions. Only 3,885 disagree with TAGE. Treating agreements as unprotected would give a shadow predictor opportunities it would never see.

Across the first 30 executions, 24,721 of 48,156 replacements occurred before the outgoing installation supplied a regular winning vote. The independent model reproduced all 59,693 outgoing sign observations, including reset state before first installation. At cutoff some entries remain live. Alternate votes and speculative reads without a corresponding regular service are outside this count. [Allocation records](bank.csv) and [totals](bank_totals.csv).

For each regular service we look at the state just before its lookup edge and consider only banks longer than the saved TAGE provider. Choose the longest previously displaced match and use the counter direction sampled at its eviction. The directories retain the last displaced sign by row, by complete key without a capacity limit, or in one shared entry for the most recent outgoing nonzero tag. Never supersede a loop selection. These are shadow decisions on the same service stream. No displaced predictor controlled the running processor.

| Extra errors after loop priority | Per row | Unlimited key directory | One slot |
|---|---:|---:|---:|
| Exit-only raw | +6,746 | +11,940 | +457 |
| Adjacent equality | +16,851 | +25,820 | +246 |
| Older bit | +14,658 | +14,169 | +784 |
| Tag-only equality | +27,963 | +69,038 | +559 |
| Row-only equality | +15,618 | +45,949 | +447 |

[All programs](directory.csv) · [All opportunities, saves and harms](directory_totals.csv) · [Training requests](requests_totals.csv). The row directory needs at least 8,448 bits before selectors and ports. The restricted single slot can fit in 25 of the remaining 28 logical bits under optimistic access assumptions. The unlimited control tests availability. Increasing retained capacity often increases exposure to obsolete directions. The [closest victim-cache approach](https://jilp.org/cbp2016/paper/StephenPruettFinal.pdf#page=4) addresses update-time restoration. An unconditional reuse of evicted information has limited novelty.

## Is one bad entry being counted many times?

Yes, partly. For adjacent equality and one record per row, the first eligible use of each selected entry adds 261 errors, later uses add 16,590 and one entry alone adds 4,294 net errors. Counting just first uses still increases errors in all 15 combinations. In the one-slot model even a hindsight choice of trust or abstain once per entry could save only 88–96 errors across all six, depending on the key. This bounds that particular fixed choice on these observed trajectories. Other prediction rules and changed trajectories can have different outcomes. See [per-program episodes](episodes.csv) and [summaries](episodes_totals.csv). These are service-time direction differences. They cannot be converted directly into retired errors or cycles.

## Exact replays and reproduction

Run `bash check.sh` here. [The scorer](score.py) restores all 60 logs from [timestamp compression](readlogs.py) and [exact selection differences](selection.py). Removing Y lines restores each original capture, stripping observations restores the corresponding core log, and exit and repeat also match all 12 [earlier Q streams](../cross/votes/README.md). A separate [C++ model](audit/replay.cc) reconstructs the banks without the Y records. [The cross-check](crosscheck.py) requires matching generations, service and unrestricted opportunity counts.

Use the [same simulator toolchain and APPS directory](../cross/REPRODUCE.md). From here, with X a new scratch directory, rebuild both passive monitors. No archive file is overwritten.

```bash
set -euo pipefail
for p in patch priority;do
    EXTRA_PATCH="$PWD/$p.py" bash ../second/core/build.sh "$X/$p"
    python3 -B ../cross/run.py "$X/$p" "$APPS" "$X/$p-out" modes.json long --jobs 4
done
python3 -B readlogs.py "$X/patch-out" "$X/logs"
python3 -B selection.py "$X/patch-out" "$X/priority-out" "$X/select"
python3 -B audit/check.py --raw "$X/patch-out"
for f in logs/*.xz select/*.xz;do cmp "$f" "$X/$f";done
```

Both captures use the 30 million cycle cap. As in the parent archive, compressed bytes can vary with compressor versions. Compare the reconstructed payloads in that case. There are no new unseen workloads here.
