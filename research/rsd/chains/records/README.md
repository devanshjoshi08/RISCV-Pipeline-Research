# Limited perceptron training records

**Ordered compression loses to earlier release in this experiment.** At two updates per tick, compact retirement records admit 189,508 additional pilot requests and 79,698 additional reserved requests over bias-only retirement at 1 KiB. Compared with correctly keyed execution, they lose 241,028 and 111,554. At 2 KiB the corresponding losses are 34,091 and 32,982. Both sizes [miss the criterion](decisions.csv).

[Plan](PLAN.md) · [All regions](results.csv) · [Grouped counts](summary.csv) · [Exact reconstruction](../replay/README.md)

## What fills the queue?

The [model](queue.cc) uses 141 row and sign bits, 128 when the bias can be regenerated, or 91 with ordered reconstruction. Add 12 bits of score, 11 votes and one saved TAGE prediction. The compact option charges 45 shared bits for replay history. This is a payload estimate. It omits owner tags, free-list pointers, PC transport, branch flags, history checkpoints, SRAM interfaces and competing predictor structures. The ordered history must advance for every branch, even a dropped request. The experiment charges only accepted update service, favoring that scheme.

Admission on a new conditional requires a free record. Release callbacks are ordered by ready tick then sequence. Unlimited service (width 0) and two slots per tick use the same trace. Service at the prediction tick frees records first. Execution feedback is eligible at observed execution. Retirement waits for the latest older completion including the current instruction. The unlimited high-water marks and tail counts agree with [live callback instrumentation](../modern/training.csv) across all 36 runs. `delayed` counts records of measured predictions serviced at a subsequent prediction or earlier with a modeled service time later than eligible. Tail entries lacking later fetches are not artificially drained. This fixed-stream replay cannot measure prediction changes.

## Live controls

The [live plan](LIVE.md) uses only keyed execution. The [new builds](live.py) use unsigned acyclic shifts and zero extension in the TAGE PC hash. No claim is made that this was the authors' intended convention. Check the unlimited first integer window against the [independent shift experiment](../modern/portability/README.md). An [independent queue](observe.cc) reconstructs slot releases and admission from each new timing file. At the end of each run it checks counts including incomplete callbacks. The predictor retains histories, TAGE training and separately stored arbiter state. The limit affects only whether the perceptron can learn. Its service bandwidth is ideal.

[Every run](live.csv) · [Aggregate counts](live_summary.csv) · [Criteria](live_decisions.csv)

At 53 records the live model dropped 251,945 of 2,926,519 scored pilot requests and 119,784 of 1,571,318 reserved requests. Removing the cap saved 8,201 cycles out of 8,002,991 (0.102%) and 273 out of 5,558,813 (0.005%). Wins covered three and four categories. Both miss the 0.25% requirement. At 107 entries the differences fall to 2,511 and −1,071 cycles. The unlimited run still loses to the distributed large TAGE-SC-L in both sets. **Stop optimizing storage for this implementation.** Exact record recovery is useful for correctness checks but does not establish that all recovered training is valuable.

In `live.csv`, `issued`, `denied`, `callbacks`, `failed` and `peak` cover the full run. The remaining prediction counts, drops, wrong-path ticks, cycles and errors are post-warm. `lost_errors` counts incorrect predictions whose own training record was unavailable. It does not attribute those mistakes to the lost training. Cycles are simulated. The storage caps apply only to the selected payload.

## Reproduction

After the [modern runs](../modern/README.md), use a disposable copy from the parent study directory. The raw loader needs the original timing files. The offline tests read the archived counters and complete simulator logs.

```sh
python3 -B records/check.py --write "$q"
python3 -B records/live.py "$q/m2/both" "$q/live"
for LIMIT in 0 53 107; do
  export LIMIT
  python3 -B frontier/run.py "$q/live" "$q/live${LIMIT}A" "$win" "$later"
  python3 -B frontier/run.py "$q/live" "$q/live${LIMIT}B" "$unseen"
done
python3 -B records/performance.py --write "$q"
```
