# Longest table tag sensitivity

The [preselected change](PLAN.md) rotates the address part of the longest tag left by one position. This costs no additional state or XOR count as fixed wiring. It may change wire lengths, placement and the usefulness of individual histories. A simulator-only switch selects alternatives.

| Joint versus matching raw | Original 45 | One-bit rotation 45 | Original nine | One-bit rotation nine |
|---|---:|---:|---:|---:|
| Native TAGE | −0.203% | −0.255% | −0.419% | −0.598% |
| With full loop | −0.059% | +0.019% | −0.430% | −0.395% |

The loop result with the alternative tag is adverse across the 45 even after omitting any one program. On the nine the rotated full-loop comparison has three improvements and six regressions. The mean and typical outcome can disagree. Standalone joint trails full loop in both groups under both hashes. No rotation was selected using these results.

On [the original COBS input](new9_sites.csv) all eight alternatives lower the raw 0x18dc error count from 151 to between 32 and 44. The change to rotation 1 still increases the total from 1,236 to 1,356 and slows execution. Formally, under the original hash the address components for the two implicated packets differ by 0x02e. A nonzero rotation of these nine bits changes that difference, breaking the identified collision for the same histories. Other collisions remain. Joint beats raw in cycles for each of the nine rotations, including zero. This does not transfer to all [data variants](../perturb/README.md).

[45 results](old45_results.csv) · [45 contrasts](old45_summary.csv) · [Nine results](new9_results.csv) · [Nine contrasts](new9_summary.csv). A suffix 0 in comparisons means the original tag for the same history and loop control. Standalone mode names without the suffix use rotation one here.

## Reproduction

Run with the [standard build prerequisites](../core/README.md). ROT and PACK must be absolute fresh scratch paths. The scripts retain all completed job outputs and require new destination archives. The first shell invocation encountered a macOS Bash empty-array expansion before the COBS sweep. The corrected runner reuses both identical builds with BUILT=1 in that case.

```bash
bash run.sh "$ROT" "$BATCH" "$NINE"
mkdir "$PACK"
for group in new9 old45; do
    python3 -B score_variants.py "$group" pack "$ROT" "$PACK"
    for t in results summary; do python3 -B score_variants.py "$group" "$t" | cmp - "${group}_$t.csv"; done
done
python3 -B score_variants.py new9 sites | cmp - new9_sites.csv
```

Run the data perturbations using the [verified batch](../perturb/README.md) at DATA/batch. The normal and v10 builds use unrotated tags.

```bash
python3 -B ../core/grid.py "$Z/normal" "$DATA/batch" "$DATA/grid" --new-inputs --pair-only
python3 -B ../core/grid.py "$Z/v10" "$DATA/batch" "$DATA/guard" --new-inputs --loop --full-only
python3 -B score_variants.py data pack "$DATA" "$PACK"
for t in results summary sites; do python3 -B score_variants.py data "$t" | cmp - "../perturb/data_$t.csv"; done
```
