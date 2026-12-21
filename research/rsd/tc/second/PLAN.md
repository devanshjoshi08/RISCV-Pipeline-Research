# Independent core transfer

Start from the earlier [decision record](../DECISION.md), commit 73dfe70. Test whether the same updater and recovery contract transfers to [SoomRV](https://github.com/mathis-s/SoomRV/tree/e680967754fc79d727e9919011e5cdcaee2cdb25). This RV32 core has a native TAGE, 64-bit history, multiple in-flight speculative loads and order recovery. Its load buffer can redirect execution without RSD's persistent one-bit memory-dependence table. The central question is whether encoding still improves cycles and which branch sites or order violations change. An absence of the RSD effect is informative.

## Predictions and contrasts

Use all 45 validated RV32 programs unchanged and all three historical cohorts. These programs are already exposed. This test is a new hardware context. The first raw smoke check on edn passed before this freeze. Report any exclusions and retain logs.

* **Raw** uses the native history and all native TAGE tables. The new compatibility adapter retains the same source and configuration on both sides. Compare the raw arm to a separate no-encoder build.
* **Long** uses P12 in the 64-bit updater, with 56 literal bits and cap 191. This changes only the 64-bit tap. It cannot separate many shorter episodes that benefited on RSD.
* **Joint** derives a 32-bit view (24 literal bits, cap 159) for the second-longest bank as well as the 64-bit code. This is the primary transfer candidate. In the GSM example, a 32-bit tap might use a phase that a 64-bit history already distinguishes. The key question is whether this pays off in a native predictor with geometric lengths.
* **Projection** keeps the raw main word, caps length at 63 and projects the 32-bit tap from the newest 63 bits. No encoded recurrence or extra checkpoint information. This is a competitor and isolates the value of extended length beyond short projection. The joint versus projection contrast includes the changed longest bank.

For each comparison report geometric mean cycle change at fixed clock, wins, ties and losses, magnitude and sign under leave-one-program-out, direction errors, memory-order redirects and startup sensitivity. Do not award a hardware speed claim without timing. Distinguish correcting a direction at predecode from the final prediction delivered to execution. Correctness requires exact retired sequence and destination matching before timing enters a score. Count coherent memory-order redirects, not every speculative load-buffer request. Run paired replay checks on the existing control and monitor compilation.

## Parallel RSD replication

The [memory learner study](memory/PLAN.md) evaluates a separate, small confirmation policy against unmodified and rotating policies at identical branch predictor storage. Count its extra state explicitly. Cross both encodings with both branch learners. Do not reclassify that memory policy as a gain from encoding.

Do not draft a manuscript. Prefer a new contained hypothesis to tuning a mode for a handful of programs.
