# Out-of-order prediction and recovery experiments

[Current dashboard](DASHBOARD.md) · [Experiment log](LOG.md) · [Closed encoding study](../tc/DASHBOARD.md) · [Interactive encoding results](../tc/cross/results.html) · [Final retention tests](../tc/survival/README.md)

This is an experimental archive on `research/tc-history-evaluation`. No manuscript. The current screens intentionally reuse exposed inputs. A positive screen would justify a new test, never independent validation by itself. Read each study's PLAN before interpreting its measurements. Follow-up files explicitly mark decisions made after seeing the primary data.

## Offline verification

Use the repository's `research/rsd` directory. Run `bash horizon/check.sh` with an ordinary assertions-enabled Python 3.11+ and a C++17 compiler. This checks both manifests, exercises archived logs and event streams, compiles the fallback replay, checks arithmetic, reconciles the six-program independent load audit and compares predictor outputs across studies. It does not simulate the CPUs or redownload traces. SHA-256 pins the exact artifacts under study. The older parent and tc archives have separate manifests.

## Fresh experiments

Use a disposable export for generation. Leave assertions enabled. External benchmarks, original raw CBP windows, per-prediction label binaries, generated RTL build trees and object files are excluded. [Trace provenance](corpus/README.md) documents availability and limits. Follow the [input and build instructions](../tc/cross/REPRODUCE.md), [CBP inputs](../cbp-time/README.md) and [later windows](../cbp-later/README.md). Set `OLD NEW EIGHT LONG` to the four verified SoomRV batch directories in that order, `EARLY LATER` to the CBP windows, `MATCHED` to the [loop-equipped model](../tc/cross/window/build.sh) with generated headers and objects, and `CBP` to a Git clone containing [the pinned CBP commit](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0). Use absolute paths. Set `WORK` to a new scratch directory. The examples below compare fresh runs with this archive.

```bash
set -euo pipefail
rv=("$OLD" "$NEW" "$EIGHT" "$LONG")
python3 -B horizon/diamond/probe.py "${rv[@]}"
python3 -B horizon/shadows/probe.py "${rv[@]}"
python3 -B horizon/targets/probe.py "${rv[@]}" "$EARLY" "$LATER"
python3 -B horizon/cascade/check.py --windows "$EARLY" "$LATER"
python3 -B horizon/load/score.py "${rv[@]}"
python3 -B horizon/recent/evaluate.py "${rv[@]}"
python3 -B horizon/bypass/collect.py "$MATCHED" "$WORK/timing" "${rv[@]}"
python3 -B horizon/bypass/check.py "$WORK/timing" "${rv[@]}"
python3 -B horizon/overrides/run.py "$CBP" "$WORK/sc" "$EARLY" "$LATER"
python3 -B horizon/overrides/check.py "$WORK/sc"
python3 -B horizon/overrides/why.py "$WORK/sc" "$WORK/why" "$EARLY" "$LATER"
python3 -B horizon/overrides/durations.py "$WORK/why"
python3 -B horizon/teacher/collect.py "$CBP" "$WORK/labels" "$EARLY" "$LATER"
for analysis in check ports queue_test; do
    python3 -B "horizon/teacher/$analysis.py" "$WORK/labels"
done
python3 -B horizon/teacher/audit/check.py "$WORK/labels/a_int/labels.bin" | diff -u horizon/teacher/audit/result.txt -
python3 -B horizon/cost/collect.py "$WORK/why" "$WORK/cost" "$EARLY" "$LATER"
python3 -B horizon/cost/check.py "$WORK/labels" "$WORK/cost"
python3 -B horizon/cost/check.py --execute "$WORK/labels" "$WORK/cost"
python3 -B horizon/cost/cap.py "$WORK/labels" "$WORK/cost"
python3 -B horizon/cost/run.py "$CBP" "$WORK/ideal" "$WORK/labels" "$EARLY" "$LATER"
python3 -B horizon/cost/feedback.py "$WORK/ideal"
python3 -B horizon/steering/run.py "$CBP" "$WORK/live" "$EARLY" "$LATER"
python3 -B horizon/steering/check.py "$WORK/live"
```

The cascade replay additionally needs the original sibling prediction files. For a new load event capture run `python3 -B horizon/load/collect.py "$MATCHED" "$WORK/dynamic" "${rv[@]}"` and compare the logs to [the retained archive](load/captures.tar.xz). The [independent audit](load/audit/README.md) expects `apps/batch` and `dynamic` under a common scratch root. Follow the individual pages for [equal-access feedback](cost/equal/README.md), [return traces](returns/README.md), [timing pilot](timeliness/README.md), [recovery](recovery/README.md), [memory](memory/README.md) and [redirects](speculation/README.md). The CPU and compiler configurations matter for byte comparisons. Unknown runtime versions, changed simulator libraries or differing generated sources require revalidation.
