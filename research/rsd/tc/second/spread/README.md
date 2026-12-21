# Two corrections to a 17-bit TAGE key

[Plan](PLAN.md) · [Independent proof](../independent/SPREAD.md) · [Circuits and proofs](../spreadcost/README.md) · [Training opportunities](../census/README.md) · [Prior art](../review/SPREAD.md)

**Complete covers all 131,072 keys on the eligible family. Its primary performance comparison is unfavorable in all three cohorts.** Eligibility means the 32 newest history bits repeat with lag 12. Fix the packet address. There are 4,096 possible templates. For each, let d be 63 minus the capped length of the current repetition, giving 32 possible values. The address is shared within a comparison. The table has 256 physical rows and one nine-bit tag per row. Covering more keys does not create more rows.

The literal high-byte mask is 0x60 XOR d. Its row and tag have rank 15 on the template and distance features. It maps each four eligible pairs to one key. Spread moves distance bit 2 from input 26 to 31, leaving all other mask bits in place. Its rank rises to 16. Complete also XORs the newest bit into the low bit of the computed tag on a match. Output parity recovers the template orientation, reaching rank 17. Supply the same change to read and training ports. The [simulator patch](patch.py) keeps the raw history, all existing checkpoints and unmodified behavior outside the class. The [general bound](../independent/TAG_BOUND.md) permits a [second bijection](../tag/README.md) that preserves even the literal row selection.

## Results

Percent change in geometric mean cycles at fixed clock. Negative favors the candidate. For the main test hold full override fixed and compare Complete with the literal readout it repairs. All of these results are exploratory. All programs had been seen.

| Candidate and comparator | [45](old45_summary.csv) | [Nine](new9_summary.csv) | [Eight](confirmation_summary.csv) |
|---|---:|---:|---:|
| Complete vs literal, full | +0.04739% | +0.05662% | +0.00184% |
| [Two-tag](../tag/README.md) vs literal, full | +0.04689% | +0.01916% | +0.03152% |
| Complete vs fixed, full | +0.01546% | −0.06486% | +0.00374% |
| Complete vs raw, full | −0.10881% | −0.13562% | −0.01603% |
| Complete vs raw, exit only | +0.00425% | −0.11708% | −0.02717% |
| Complete vs ordinary native, no loop | −0.02468% | −0.13773% | −0.08239% |

The choice of comparator matters. The first row adds 339 and 70 direction errors on the first two cohorts, then saves 24 on the last. The median cycle change is zero in each. The simpler native comparison in the last row looks favorable, but gives no evidence that the repair beats alternative short readouts or a dedicated predictor. With exit-only the mean on the first 45 regresses despite 21 wins and 12 losses. Evaluate every paired result in the [viewer](../results.html).

The [training census](../census/README.md) finds only four merged eligible keys at one address under literal, all with one direction each. Complete also alters assignments relative to other addresses and ineligible histories. Interference, cold state and eviction remain possible. The proof applies to the full mathematical domain. The measured processor does not need to visit it uniformly or even reach every one of its points. The logic cost increased versus raw, and one overload required a gate resize before quoting the final estimate. No evidence justifies selecting this repair for higher throughput.

## Reproduction

Use fresh absolute scratch and PACK directories, with batch paths from [the fixed control](../threshold/README.md). Use the [ordinary prerequisites](../core/README.md). The final loop checks the archived scores.

```sh
set -eo pipefail
bash run.sh "$Z/spread" "$BATCH" "$NINE" "$FINAL"
for g in old45 new9 confirmation;do
    python3 -B score_keys.py "$g" pack "$Z/spread" "$PACK"
    for k in results summary; do python3 -B score_keys.py "$g" "$k" | cmp - "${g}_$k.csv";done
done
```
