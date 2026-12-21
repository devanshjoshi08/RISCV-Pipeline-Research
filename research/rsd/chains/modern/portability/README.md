# Executed shift counts in PIP on a_int

Apple Clang 21.0.0 (clang-2100.1.1.101, arm64-apple-darwin25.5.0) reported **three predictor source locations** with invalid shift counts. This checks only the [both control](../CONTROLS.md) on a_int, including warm-up. The predictor used C++17, `-O3 -DNDEBUG -DNO_IDIOT -gline-tables-only -fsanitize=shift`. The prebuilt calendar-fixed simulator library was unchanged. Its SHA-256 was `051c9d0d11ae8dda2ffbe23a48d035543c8192e6d9855696b4af04b240d32e04`.

* In `idioms/perceptron.h` lines 350–362 and 954, the history is 64 bits and the selected feature uses 40 slots. Lines 359 and 362 shift the integer literal 1 and a promoted Boolean, both 32-bit signed operands here. Assigning the result to a wider object comes too late. UBSan first reported exponent 35 at both lines. Separate counters found 90,351 of 310,089 updates at indices 32–39. In order those counts were 51,870, 1,309, 13,107, 1,434, 16,904, 658, 3,671 and 1,398. Another 2,010 updates used index 31. This exponent is in range, but on this target the signed mask can clear higher slots and the converted set bit can fill them.
* In `cbp2016_tage_sc_l.h` lines 824–830, gindex shifts a 32-bit unsigned PC by the absolute difference between 10 and the history number plus one. UBSan first reported 32 at line 828. The loop at lines 898–903 evaluates odd histories 41, 43, 45 and 47 with exponents 32, 34, 36 and 38. Each was evaluated 620,139 times across prediction and execution-time recomputation. Index computation precedes the enabled-history test. The paired positions 42 and 46 are disabled and 44 and 48 remain enabled.

The original and counter-instrumented UBSan runs each reproduced the archived [timing digest](../runs.csv). Both separate sensitivity builds use 64-bit unsigned operands for the two acyclic shifts and guard the history length. One uses the low five bits of the TAGE shift count. The other zero-extends the already truncated PC to 64 bits before shifting. Both ran with fatal shift checks and completed cleanly.

| Predictor variant | Measured cycles | Direction errors | Charged wrong-path ticks |
|---|---:|---:|---:|
| Archived both | 994,985 | 10,651 | 715,456 |
| Unsigned history and modulo-32 TAGE shift | 993,306 | 10,676 | 714,297 |
| Unsigned history and zero-extended PC | 994,448 | 10,626 | 715,201 |

Each row scores 293,183 conditional predictions after a 400,000-instruction warm-up. The two explicit conventions produce different answers. The comparison with the original changes both shift sites together, so it cannot isolate an acyclic effect. The test does not establish intended semantics, complete portability or effects in other windows.

## Reproduction

Use [run.py](run.py) with the predictor directory produced by [factor.py](../factor.py), the verified early integer trace and a fresh output path. It checks the two source digests, the decompressed trace digest and the original and counter-instrumented timing digests. Logs, binaries and timing streams stay in scratch. [patch.py](patch.py) can also stage either explicit convention alone. Its new directory links to the existing simulator library directory.

```sh
src=/tmp/tc-slices.EDxG2BWK/m2/both
trace=/tmp/rsd-cbptime.nDB1RNE5/windows/int.gz
out=$(mktemp -d /tmp/pip-shifts.XXXXXXXX)
python3 -B run.py "$src" "$trace" "$out/test"
python3 -B patch.py "$src" "$out/standalone" zero
```
