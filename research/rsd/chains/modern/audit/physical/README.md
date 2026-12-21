# Which differences survive address reduction?

The [original audit](../README.md) compared the raw values in `featureIndices`. This check separately observed how the [deposited code](https://doi.org/10.17863/CAM.119036) maps each value to the magnitude and sign arrays on the same corrected a_int window. The measured population excludes the first 400,000 instructions.

**Every changed vector still differs in at least one magnitude row here.** This includes 267,887 of 293,144 execution callbacks, 160,606 of 172,095 entries into training and 80,532 of those training entries with opposite outcomes. No measured vector differed only in sign selectors or only in unused high bits. Individual feature slots do exhibit both cases.

| Among 1,893,045 feature slots on the training path | Count |
|---|---:|
| Different magnitude row | 1,510,896 |
| Same row, different sign selector | 2,373 |
| Same row and selector despite different raw index | 2,143 |
| Identical raw index | 377,633 |

The first two rows together give 1,513,269 changed physical targets. A slot means one table's primary lookup/update target for one callback. Magnitudes are shared between the two signs in a row. A change in sign selector alone leaves that shared magnitude in place. Neither an address change nor entry into training implies a changed stored value. This check excludes secondary magnitude adjustments, saturation effects and prediction effects. The vector result applies to this window only.

## Independent address check

In `idioms/perceptron.h` lines 29–79, each table uses `(idx >> 1) % SIZE` for its magnitude row and `idx % 2` for its sign selector. The instantiated feature order at lines 954–983 gives nine 4096-row tables and two 2048-row tables. [observe.py](observe.py) queries each table's actual `getUnsignedIndex` and `N_SIGNS` through a read-only method. It checks both the consumed and executing-branch indices against a separate low-13-bit or low-12-bit mask on every callback. The ordinary log, timing records and predecessor audit's FIFO records retain the [pinned hashes](../hashes.txt).

[patterns.csv.xz](patterns.csv.xz) preserves a histogram of post-warmup flag, training flag, opposite outcome flag, raw-difference mask, magnitude-row-difference mask, sign-selector-difference mask and frequency, in that order. Each mask uses bit zero for the first feature. [verify.py](verify.py) reconciles all raw-difference counts by population with the previous joint table and regenerates [vector and slot counts](summary.csv) and [per-feature counts](features.csv).

Run the first command here for the offline check. The last two commands regenerate the observation with [the same environment](../../../BASELINES.md) in a fresh directory and verify the raw hashes.

```sh
python3 -B verify.py
python3 -B observe.py "$CALENDAR" "$work/cbp2025-pip.tar.xz" "$FIRST/int.gz" "$work/physical"
python3 -B verify.py "$work/physical"
```
