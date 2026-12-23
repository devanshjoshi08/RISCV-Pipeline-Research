# Independent GPU check

The three runs use the original kernels with a separate execution harness. Eight further numeric prefixes are held out from both original panels. Every emitted ID is retained and copied to host inside the timed region. No audio is rendered. Prefill, loading and compilation are excluded. All arms run on one warm sequence of 32 rows per case. There is no host synchronization per ordinary target step. See [protocol](PROTOCOL.md).

## Timing

| Arm | First median ratio | Second median ratio | Mean ms over both | Geometric ratio over eight paired means |
|---|---:|---:|---:|---:|
| AR1 | 1.202 | 1.087 | 276.56 | 1.200 |
| AR2 | 1.148 | 1.123 | 263.47 | 1.153 |
| AR2 dispatch every four | 1.045 | 1.247 | 271.55 | 1.186 |
| AR2 final dispatch only | 1.284 | 1.164 | 278.02 | 1.214 |
| Per-head verification and update | 1.104 | 1.239 | 290.46 | 1.250 |
| Product verification, fresh updates | 0.978 | 1.053 | 237.21 | 1.026 |
| Product verification, per-head updates | 1.000 | 1.000 | 229.50 | 1.000 |

Ratios divide each comparator's elapsed time by that of the last row. Both reproducibility orders yield identical outputs and pass counts for all 72 lane/arm combinations. The best fixed same-law AR dispatch, AR2, is slower on all eight paired means. An additional timing run compiled four AR2 steps together. All sampled AR2 sequences still matched the nonunrolled arm. The unrolled control's paired median ratio was 1.258. The small panel and large between-run variation weaken precise percentage claims. The fresh-update comparison provides little support for a benefit specific to the per-head deferred update. These trials share the underlying GPU implementation with the pilot.

## Numerical limits

* AR1 produced different trajectories from AR2 on all eight test lanes. It is a useful speed control with a different reduction order. Mean per-head TV against AR2 on four actual corrected prefixes ranged from 0.00273 to 0.00341.
* Re-evaluation through a two-row target reproduced every checked CDF at all 351 active columns, including discarded proposals, and the final committed KV cache on four lanes. Rational replay of the leaf donor and product gate decisions matched the actual sampled outcomes on all 351 rows and 2,808 head tests. See gates.py and gates.txt.
* The effective acceptance probabilities still differ. The source consumes an odd midpoint on a 23-bit grid for each coin. Instrumenting the actual shader with a binary search over those outcomes gave nonzero root discrepancies on 314 of 351 rows, maximum 3.43e−7. The largest inspected internal cumulative discrepancy was 1.10e−6. This measures local reached thresholds, without a joint trajectory-error bound.
* A controlled device example confirms finite bias. A deterministic last-token proposal and target with 8,388,609 of 16,777,216 tickets on that token yielded actual probability 1/2 under both head and product gating. The discrepancy is exactly one target ticket. See witness.py and witness.txt. The integer-CDF experiment supports empirical timing under an approximate controller. Mathematical maximal coupling's exact distribution does not automatically transfer to this implementation.

## Reproduction

Use the existing offline environment and frozen GPU kernels in ../../frontier/music. All GPU programs should run separately from other timed work. The harness reads the original model inputs and stores only summary records in this folder.

```sh
sh run.sh bench.py > run1_trial.csv
sh run.sh second.py > run2_trial.csv
sh run.sh unroll.py > unroll_trial.csv
sh run.sh gates.py
sh run.sh witness.py
python3 compare.py
```

compare.py reads the frozen bench.csv and repeat.csv. Original source identities are in inputs.sha256. The numerical check instruments only a private source string. The on-disk Metal files remain unchanged.
