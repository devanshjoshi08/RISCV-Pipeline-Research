# Why the reference can exceed its width

The [independent audit](../audit/README.md) found 12 demand memory operations at one tick on an eight-lane machine. The largest count anywhere in the 12 exposed windows is 32. This is an issue with the pinned [calendar source](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/resource_schedule.cc) and [header](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/resource_schedule.h). It does not establish a bug in other revisions or in a physical core.

* Moving to a larger circular array changes which slot represents a given absolute tick. The original implementation copies by old index. With base 300, reserve tick 300, grow by reserving 601, then try 300. A width-one calendar should return 301.
* Bit masking requires power-of-two depth. Growth in increments of 256 can produce depth 768. Reserve 512, reserve 0, then try 256. Distinct ticks can collide.

[Rebuild](rebuild.py) doubles until the calendar fits and reindexes the current time interval. A separate absolute-tick map in [unit.cc](unit.cc) and the two directed cases produced [142,218 discrepancies on the original and zero on the revision](unit.txt) in 800,006 checks per build. These correlated checks are regression cases. Their failure fraction has no workload interpretation.

## Paired simulation

[Demand issues](lanes.csv) include warm-up and exclude prefetch reservations. The final three columns below use 2M measured instructions per window with drain. Deltas are corrected minus original.

| Set | Excess memory issues / ticks | Excess ALU issues / ticks | Δ cycles | Δ direction errors | Δ wrong-path ticks |
|---|---:|---:|---:|---:|---:|
| Pilot | 1,204 / 504 | 4,320 / 850 | −3,556 | +20 | −1,483 |
| Reserved | 382 / 198 | 26 / 8 | +1,527 | +109 | +3,270 |

Corrected demand issues never exceed eight memory or sixteen other operations. The changed waits affect subsequent memory and predictor behavior. Retain [individual differences](deltas.csv) including the seven zero-cycle changes. All recorded screen decisions in the **frontier, loads, leverage and credit** tables agree between versions. A [separate intervention](../equal/README.md) finds a sign change on compression. Avoid inferring robustness for older studies that have not been rerun.

The corrected cohort also tests the B/C register guards against their own numbers. [RF reconstruction](../frontier/rf.cc) found zero operand-ready discrepancies on any native timing stream. The equal-access intervention isolates only the calendar. See [build instructions](../README.md) for both.

To recheck the unit after building, run from the parent study directory with `q` pointing to the scratch root. Different standard-library random generators may affect randomized cases.

```sh
for version in native calendar; do
  corrected=0
  if [ "$version" = calendar ]; then corrected=1; fi
  lib="$q/$version/lib"
  c++ -std=c++17 -O2 -I"$lib" scheduler/unit.cc "$lib/resource_schedule.cc" -o "$q/caltest"
  "$q/caltest" "$corrected"
done
```
