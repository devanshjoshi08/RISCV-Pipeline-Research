# Dedicated loop predictor on SoomRV

The [planned control](PLAN.md) does learn the two dominant raw failures. In the [pilot](pilot.tar.xz), cover PC 5860 fell from 697 to 16 misses and duff PC 6164 from 632 to 14 with either rule. In the guarded 45-program comparisons, raw plus exit-only uses 0.504% fewer cycles than ordinary raw, with 34 faster, 6 ties and 5 slower. Full override saves 0.476% with 28 faster, 6 ties and 11 slower. Standalone joint trails those by 0.303% and 0.274%. Adding joint to the exit rule costs 0.001% and adding it to full saves 0.059%. Removing sudoku reverses the latter to a 0.057% loss. See [all contrasts](guard_summary.csv), [all runs](guard_results.csv), [packet votes](guard_counts.csv) and [nine new programs](../validation/README.md).

## Logical capacity

Both configurations use the five native 256-row tagged arrays. Each entry holds a 9-bit tag, two usefulness bits and a two-bit counter. The ordinary array budget is 4,096 × 2 + 5 × 256 × 13 = 24,832 bits. Loop builds shrink the base table to 2,048 entries, releasing 4,096 bits.

| Added state | Bits |
|---|---:|
| 32 sets × 3 ways × (10 tag + 10 count + 10 learned length + 2 confidence + 2 age + body direction + valid) | 3,456 |
| 32 speculative records × (15 packet address + 1 direction + valid) | 544 |
| Two 32-bit masks storing original TAGE prediction and eligibility | 64 |
| Global victim pointer and two registered outputs | 4 |
| Total | 4,068 |

This leaves 28 logical bits unused. Smaller base addresses also shrink base-index registers. The 64-bit word, shared core controls and 32 existing checkpoint records are common. Storage accounting excludes simulator-only selectors, monitors and wiring. The [isolated loop lookup](../loopcheck/README.md) spans 2.72 ns before training, storage and physical connections. Thus a fixed-cycle advantage for this aggressive comparator is insufficient for a wall-time comparison.

## Policy and revisions

The [three-way predictor](trip.sv) uses the low 15 halfword address bits of a fetch packet. Set index XORs bits 5…1 with 10…6. Tag holds bits 14…6 and bit 0. Mispredictions trigger allocation. A saturating two-bit confidence counter requires three repetitions of a previously observed body length. Only 3…1022 are eligible. Exit mode overrides for the expected reversal. Both mode also predicts the body below that count. A concurrent lookup uses the learned streak and pending predictions for the packet, including the newly saved prediction. Any pending opposite prediction suppresses the vote. A retire changes the committed state on the edge. The earlier prediction may still have counted in that cycle. Recovery drops the redirecting packet as well as younger requests. This can lose a surviving earlier branch in the same packet. The loop predictor is approximate. Its training and counters need not reconstruct all retired directions.

* The [first pilot](pilot/first.py) mixed direction-only and second-offset updates. An independent review caught that mismatch. [Version 8](patch.py) restricts votes to real target-buffer conditionals and trains only the matching saved branch offset. The TAGE learner retains its original prediction. History and recovery use the delivered direction. The capacity-only arms disable overrides. [Earlier results](results.csv) remain available.
* The [passive audit](audit.py) exactly replays all 270 earlier runs after removing diagnostic lines. It counts one dropped update at the native queue and 1,250 cases where inclusive recovery clearing touches a valid slot at the next unissued ID while stalled, excluding 1,099 simultaneous retirements. These are possible record losses, not counted mispredictions. A flush also often removes the redirecting packet itself. The [audit table](audit.csv) retains every count.
* The [guarded version](guard.py) protects the unissued boundary, clears a pending record when an incoming native update is lost, and releases a serviced packet even without a qualifying training offset. It leaves the native queue unchanged. [All 270 comparisons](changes.csv) show zero change in cycles or direction errors. Use this version for new experiments. The [independent unit tests](../loopcheck/README.md) cover wraparound, queue overflow and concurrent events.

## Reproduction

Run from this folder with the [core prerequisites](../core/README.md) and the same input directory. Z must be an absolute existing scratch directory with no targets below it. Each archive command writes only new files.

```bash
for v in v7 v8 v9 v10; do
    case "$v" in
        v7) patch=pilot/first.py ;;
        v8) patch=patch.py ;;
        v9) patch=audit.py ;;
        v10) patch=guard.py ;;
    esac
    EXTRA_PATCH="$PWD/$patch" bash ../core/build.sh "$Z/$v"
done
for v in v7 v8; do bash test.sh "$Z/$v" "$BATCH"; done
python3 -B archive.py "$Z" "$Z" pilot
for pair in v8/trips v9/audit v10/guard; do
    name=${pair#*/}
    python3 -B ../core/grid.py "$Z/${pair%/*}" "$BATCH" "$Z/$name" --loop --jobs 4
    python3 -B archive.py "$Z" "$Z" "$name"
done
```
