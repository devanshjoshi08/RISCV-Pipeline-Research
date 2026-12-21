# One-index memory interventions beyond GSM

## Scope and selection

This is an exploratory follow-up to the [GSM diagnostic](../PLAN.md). We used the [ordinary-run comparison](../divergence.md) to fix the cases and thresholds in [selection.csv](selection.csv) before starting these interventions. The [selection script](freeze.py) considers all 90 pairs of raw (30) and P12 (38) runs across the compact predictor (ct) and three-way loop control (cl). Of 18 pairs known to finish with different memory-dependence index sets, 11 differed at exactly one index. Both GSM pairs already had separate experiments. All remaining nine pairs enter here. No program was selected on the size or sign of the observed cycle difference. Choosing cases after observing different final sets precludes a whole-suite performance inference.

For each selected model and program we ran both histories with two [memory controls](../../../../experiments/instrument.py). Suppression blocks all natural training of the selected index. Injection blocks those same writes and sets that bit once, as soon as the native committed instruction threshold has been reached and the single write port is available. The threshold is the first natural write count in the ordinary arm that learned the index. All other entries retain native learning. The order, timing and set of those other updates can change. A common threshold does not guarantee identical write times or even identical committed counts.

## Paired outcomes

Each gap is P12 minus raw cycles for that program. A negative gap favors P12. Changes in gap can include downstream effects on branch behavior, cache misses and further memory training.

| Program | Model | Index | Ordinary | Suppressed | Injected |
|---|---|---:|---:|---:|---:|
| fdct | ct | 599 | −3,120 | −2,275 | −2,759 |
| picojpeg | ct | 450 | −3,093 | −3,374 | −4,064 |
| sglib-combined | ct | 37 | +4,297 | +2,753 | +2,591 |
| tarfind | cl | 627 | +124 | +124 | +124 |
| jsmn | cl | 761 | +1,259 | −1,852 | −24 |
| libcsv | ct | 447 | +5,596 | +5,596 | +5,596 |
| picohttp | ct | 843 | +3,963 | +11,296 | −7,494 |
| bitcount | cl | 832 | −2,318 | −2,956 | −2,318 |
| bitonic | ct | 524 | +3,964 | +5,674 | +3,118 |

Two of nine pairs changed ordering. In jsmn, suppression and injection both moved P12 ahead. The injected gap was just 24 cycles out of about 1.45 million. In picohttp, injection moved P12 ahead while suppression widened its deficit. The corresponding P12 minus raw direction miss gaps for picohttp were +95 ordinary, +391 suppressed and −334 injected. The direction results can therefore change with a memory intervention. Both controls left the cycle gaps unchanged on tarfind and libcsv.

All 36 runs finished below the 40-request logging cap. The final sets of learned indices agreed in six pairs after suppression and six after injection. The sets still differed for picojpeg and sglib-combined under both treatments, for bitcount after suppression, and for jsmn after injection.

Each of 18 injected runs applied the selected index exactly once. Fifteen writes reached the requested committed count. The others were late by one instruction on sglib-combined raw, two on tarfind P12 and one on bitcount P12. On tarfind P12, a natural write to index 637 occupied cycle 166,451 at count 124,297. Index 627 was written on the following cycle at 124,299. Even when counts match, the injection can occur on a different cycle. The jsmn raw injection was three cycles earlier than the original write.

**Execution note.** After the 18 two-mode launches completed successfully, the outer shell returned 127 because a preflight check was added to the running launcher. All 18 job summaries were present. The completed 36 runs passed the offline and scratch comparisons. A dry run of the final launcher generated all 18 expected commands and exited successfully.

## Reproduction

Run from this directory with Python 3.10 or newer. The [offline check](check.py) verifies the frozen selection and all 36 jobs. It reads the [archived logs](runs.tar.xz), the original native controls and architectural references. It compares both [job measurements](runs.csv) and [paired contrasts](effects.csv) byte for byte. On the side that never wrote the index, suppression must reproduce all native summary fields and all logged memory requests and applications.

```sh
python3 -B freeze.py | cmp - selection.csv
python3 -B check.py
```

For a fresh run, use absolute paths. Build the ordinary [patched RSD](../../../run/build.sh) in a fresh core directory. Supply the existing images for the [earlier](../../../run/README.md), [recent](../../../unseen/README.md) and [transfer](../../../transfer/README.md) cohorts. OLD, EXTRA and EXTENDED are the original workloads, holdout and extended directories used by the [RSD harness](../../../../e22/run.py). The output directory must be new. The [launcher](run.sh) runs one two-mode pair at a time.

```sh
bash run.sh "$OUT" "$CORE" "$OLD" "$EXTRA" "$EXTENDED" "$RECENT" "$TRANSFER"
python3 -B check.py --replay "$OUT"
```

Replay compares all deterministic log lines, register files, serial outputs, image digests and simulator summaries. To reconstruct the archive in a disposable copy without an existing runs.tar.xz, use `python3 -B check.py --pack "$OUT"`. Verilator's timing and path annotations can differ across builds.
