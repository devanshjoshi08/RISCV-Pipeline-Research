# Portability test on CBP 2025 TAGE-SC-L

[Pre-run choices](PLAN.md) · [Per-window results](results.csv) · [Summary](summary.csv) · [Fold deltas](folds.csv) · [Raw logs](logs.json.xz)

**Neither readout gave a stable cycle improvement.** We reused the two windows for each of six trace categories, for 24 million measured instructions per arm. The unmodified stock predictor and instrumented raw control agreed in every epoch. They each missed 74,257 of 2,926,519 measured conditional branches. The quantized readout saved 44 misses overall, with more cycles on six windows and fewer cycles on six.

| Readout | Miss change | MPKI change | Earlier cycles | Later cycles | All cycles | Faster / tied / slower |
|---|---:|---:|---:|---:|---:|---:|
| Literal bit 31 | +156 | +0.006500 | −0.021349% | +0.056470% | +0.017553% | 4 / 0 / 8 |
| Quantized | −44 | −0.001833 | −0.021543% | +0.061414% | +0.019927% | 6 / 0 / 6 |

Cycle percentages are geometric means of paired variant/raw ratios minus one. Positive means more cycles. Each 2.4-million-instruction window discards its first 400,000 instructions and includes the final drain. Excluding the drain gives +0.017884% and +0.019925% respectively. The leave-one-window-out ranges are −0.003161% to +0.033579% and −0.019208% to +0.036799%. The two windows of each category are related, so these checks describe sensitivity without estimating population uncertainty.

Of 3,464,010 live conditional lookups including warm-up, literal changed both rows and the tag on 777,383 (22.44%) and quantized on 772,699 (22.31%). Saved-history lookups are counted separately in the [summary](summary.csv). A nonzero change to the keys does not imply a different prediction.

## Which feature can support the readouts?

The [pinned reference](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0) has **no native 32-bit tagged history**. Its [geometric schedule](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L517-L580) runs through 26, 37 and 54 bits. Both ways at 37 are active. The [statistical corrector](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L72-L75) uses 40, 24 and 10 backward-taken bits. Its nominal accounting charges [40 bits](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L377-L380). That word alone cannot support the exact two readouts. All zeros and a single one in position 40 have the same low 40 bits but give different masks. Directly retaining the required 63 or 61 raw bits there would cost another 23 or 21 bits per raw copy, despite the available host integer width. Translating all thresholds up by eight for a 40-bit view would require 71 or 69 raw bits. The SC inputs remain unchanged.

The experiment applies the **same two 32-bit functions** as the [SoomRV readout study](../quantcost/README.md) to the newest 32 positions of the existing 37-bit TAGE pair. Positions 32 through 36 are unchanged. Their raw values may still affect the suffix test. The [native sequence](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L1188-L1225) mixes PC and direction. The [caller](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cond_branch_predictor_interface.cc#L69-L104) supplies types 0, 1 and 2. The helper’s target injection for type 3 is unreachable here. It advances two or three bits per branch, including nonconditionals. A 12-bit period here does not mean 12 conditional branches. These are implementation portability tests in a different predictor, with related inputs previously used in [the corrector study](../../cbp/README.md).

## Paired rows and training

The [patch](patch.py) computes an eight-bit XOR mask at positions 24 through 31. Let n be the first mismatch at offset 12 or greater against the bit 12 positions newer. Literal uses zero below n = 32 and 159 − min(n,63) otherwise. Quantized sets mask bit i for n ≥ 33+4i. [Code and independent rescan](readout.hpp) use at most 63 and 61 mixed-history bits, respectively. Both masks leave the live and saved history data untouched.

For a difference D equal to this mask shifted left by 24, let Fw(D) be the XOR of successive w-bit chunks. Stock [folded-history updates](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L280-L309) are linear in the history bits. The [stock hash](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L822-L839) therefore needs the following changes to reproduce folding the full viewed word.

* Row 11 receives an XOR of F10(D).
* Both tags receive the XOR of F8(D) and F7(D) shifted left by one.
* [Row 12](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L894-L923) is derived from the updated first row and tag as in stock. Its net row delta is the XOR of the two preceding deltas.

Shared-bank offsets follow this operation and keep their original calculation. All other banks retain their original hash formulas. At fixed PC and path, literal produces 33 distinct changes including zero on each row and the tag. Quantized produces nine changes on each row and eight on the tag. Masks 0x01 and 0xff both give tag delta 17, with distinct row changes. All nonzero masks alter both rows and the tag.

[Prediction](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L1019-L1031) checkpoints the original history under a unique instruction identifier. [Execution](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L1232-L1258) reruns prediction using the saved history before stock training. The readout uses the supplied snapshot in each case. At every lookup both original sets of 10-, 8- and 7-bit folds are checked against the raw 37-bit word. The changed row and tag are compared with independent bitwise recomputation. There is no reordering, new admission policy, altered loop policy or changed SC feature. Table contents and subsequent training decisions can naturally diverge.

## Storage boundary

The main predictor already [accounts for 3,000 raw mixed bits](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L350-L362), far exceeding 63. Its [history structure](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L314-L339) holds a 4,096-element circular buffer and pointer and is copied at prediction. The scored software adds no history state, checkpoint fields, table bits or predictor state used to make decisions. It does require reading the relevant history and computing the mask. Monitor counters and recomputation assertions are diagnostic only. This is within-implementation accounting. The absolute printed budget has the [previously noted limitations](../../cbp/README.md#limits).

A checkpoint implementation storing folds alone could hold the adjusted 10/8/7-bit values in its existing fields at prediction instead of saving extra raw history. This follows because the saved TAGE folds in this reference are used only for lookup replay. The repair assignments restore loop state. The active raw folds must remain unmodified. A separate [synthetic test](test.cc) verifies this alternative for each tested word, preserving both final rows and tags. The scored software uses the native snapshot. A design requiring raw-fold rollback and no retained raw snapshot could instead save the mask class separately, requiring six bits for 33 literal classes or four bits for nine quantized classes in a fixed-width code. No claim is made about wire, port or timing costs.

## Reproduction and checking

The [driver](run.py) verifies each decompressed window hash against the [early](../../../cbp-time/windows.csv) and [later](../../../cbp-later/inputs.csv) tables. Run here with Python 3.10 or newer and assertions enabled. The first command checks archived evidence offline. For a fresh build set CBP to the upstream Git checkout, EARLY and LATER to the two window directories. Use a C++17 compiler, make and zlib.

```sh
python3 -B verify.py
work=$(mktemp -d)
bash build.sh "$CBP" "$work/ref"
bash check.sh "$work/ref" > "$work/probe.log"
python3 -B run.py "$work/ref" "$work/jobs" "$EARLY" "$LATER"
python3 -B verify.py --scratch "$work"
```

The [checker](verify.py) requires complete logs from 48 runs, including byte-identical stock logs against the earlier archived reference. Removing three instrumentation lines must restore the full stock log from the raw control. It checks seven epochs per run, including the final zero-instruction drain, verifies branch counts and reconstructs the per-window results. The [UBSan probes](probe.log) exercise 1,060 synthetic histories per mode with five motifs, all first-mismatch positions including a full match, boundary-crossing pointers and different live data after snapshot. They check all 36 final rows and tags including native paired indices and bank offsets. These synthetic ring contents are for structural checks. The trace driver supplies actual outcomes to history updates and delays learning to execution, with perfect indirect prediction. It does not simulate wrong-path history, checkpoint bandwidth, readout latency or circuit timing.
