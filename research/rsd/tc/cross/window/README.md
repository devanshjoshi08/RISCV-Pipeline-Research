# Reusing parity in short history banks

[Pre-run plan](PLAN.md) · [Two-port patch](patch.py) · [All 612 comparable observations](results.csv) · [Paired comparisons](summary.csv) · [Independent replay](../external/README.md) · [Routed layout](../layout/README.md)

For W = 4, 8 and 16 compute e = 1 if the latest W history bits equal their immediate predecessors W positions earlier. In each of those tagged banks, XOR e into the most significant row bit and the most significant tag bit. Apply exactly the same change when computing the training key. The 32-bit and 64-bit banks, history storage, checkpoint recovery and pipeline are unchanged. We call this `repeat` or Q. Adjacent equality includes all-zero startup history. It need not indicate a loop, a first occurrence or a future continuation.

## What can be recovered?

Fix a fetch packet PC. After subtracting its XOR contribution, each bit of the native W-bit word appears twice in tag parity, including the wraparound bit. Thus parity is zero. In Q, the adjusted tag parity gives e. XOR it back out of both high bits and the original row and tag are recovered. Consequently no two previously distinct **keys at that PC** merge. An arbitrary extra bit such as h[W] has the same guarantee. Parity recovery is an analysis device and needs no decoder in the lookup path.

At W=4 and 8, the address-adjusted row gives the whole word. At W=16 the native map has rank 15 and loses the choice between a word and its complement. The modified key retains that ambiguity. Q has 32, 512 and 65,536 reachable keys per address at these widths. These supports describe all possible histories, well beyond one resident entry per row. See [the fixed-address proof and precedent](../audit/SHORT.md), [independent inversion](../inverse/README.md) and [alternate wires](../route/README.md). Reassigning keys may merge different PCs and can change row conflicts even at one PC.

## Controls and transfer

The [logical budget](../../second/loop/README.md) caps all modes at 24,832 bits of predictor storage plus common state. Ordinary native TAGE uses 4,096 bimodal entries. Loop arms exchange half of those for a three-way 96-entry trip-count predictor including pending records and recovery bookkeeping, with 28 bits left over. This matches capacity within 0.12%. Port, logic and timing costs differ.

- `raw` is ordinary TAGE and the no-extension `native` build checks its behavior. `long` and `joint` use earlier P12 choices with ordinary TAGE. The **group** `long` labels the six longer applications, independently of the **mode** `long`.
- `exit` adds the loop predictor with exit-only override to the smaller base. `both` also predicts loop bodies. Both use native history. `literalE` changes the [period-12 readout](../../second/quant/README.md) in the 32-bit bank of exit.
- `repeat` changes only the short keys of exit. `older` sends h[W] down the same two wires. `combined` combines repeat with literalE. There is no adaptive choice among them.

| Cycle change for repeat, % | vs exit | vs older | vs both | vs ordinary raw | Win / tie / loss vs exit |
|---|---:|---:|---:|---:|---:|
| Earlier 45 | +0.05272 | +0.02366 | +0.02456 | −0.45162 | 23 / 4 / 18 |
| Earlier nine | −0.13107 | −0.09912 | −0.10220 | −0.64232 | 5 / 0 / 4 |
| Earlier eight | −0.04201 | −0.32509 | −0.15066 | −0.08460 | 5 / 0 / 3 |
| New six | −0.04735 | −0.02371 | −0.02251 | −0.41395 | 3 / 0 / 3 |

Each percentage is 100 times the geometric mean of per-program cycle ratios minus 100. All six [preselected applications](../apps/README.md) passed. Only this last cohort was unseen at mechanism freeze. There were 186 new runs on the earlier 62, plus 60 on the six including six native anchors. The other rows reuse verified controls. Earlier cohorts and subsequent ablations are exploratory.

On the six, exit alone saves 0.36677% versus ordinary TAGE. Credit for that difference cannot go to Q. Against exit, Q saves 421 retired direction errors with 417 from SMAZ and Quadsort. It worsens 120 sites while improving 93. The median cycle change is −0.00588%. Single omissions run from −0.05977% to −0.02344%, but excluding both major contributors reverses the sign. Against older, 48 fewer errors accompany 188 additional redirects. The [phase replay](../external/README.md) finds almost no body-cycle difference versus older if Quadsort is omitted. LiteralE loses 0.02866% to exit. Adding it to repeat costs 0.01713%. The six reveal sensitivity to the workload mixture and controls.

There is no general performance case. The small cycle advantage on the six leaves room for only 0.04737% more period versus exit. A new comparator at the address or tag input must fit within existing slack to retain that advantage.
