# Shortening the two-update recovery path

The [original joint implementation](../encoding/README.md) produced useful keys at a high cost. It evaluated a conditional append on a saved word, sometimes applied a second append and finally extracted a short history. The [parallel control](control.svh) instead computes the possible results from the input word in parallel. It selects among the unchanged, earlier, corrected and dual results. Both TAGE ports keep their original indexes and tags.

| History implementation | Logic area µm² | History → read ps | Saved → read ps | Training ps | Worst ps |
|---|---:|---:|---:|---:|---:|
| Native raw | 1,706.124 | 398.29 | 488.72 | 558.67 | 606.29 |
| Raw with common control factoring | 1,364.314 | 461.66 | 529.65 | 586.21 | 650.35 |
| Serial long | 2,429.112 | 847.67 | 1,368.09 | 705.58 | 1,368.09 |
| Parallel long | 1,905.890 | 727.37 | 738.99 | 699.91 | 756.94 |
| Serial joint | 2,921.478 | 1,183.23 | 1,681.90 | 1,237.80 | 1,681.90 |
| Parallel joint, one 64-bit word | 2,626.750 | 899.52 | 904.50 | 864.82 | 904.50 |
| Parallel joint with 7 extra saved bits | 2,380.168 | 758.22 | 788.86 | 768.50 | 788.86 |

[Original estimates](../encoding/summary.csv) · [New estimates](summary.csv) · [Independent review](audit.md) · [Checkpoint cost](../checkpoint/README.md)

These are static Nangate45 combinational slices with ideal wires and a 4 fF output load. Each includes the native update, read and training address logic. The table arrays, processor critical path, placement and clock are outside this test. The 46.2% drop in worst joint delay is relative to the serial implementation of the same mathematical function. The new path still exceeds both raw controls. The ABC estimates use different timing conventions. Do not convert the ratios to CPU frequencies.

## Exact offsets and redundant storage

The [dual update](dual.svh) directly computes the two appended outcomes using one saturated decrement by two. See its [proof](proof.md). In the [short readout](look.svh), let n be the current length of the newest suffix with period 12. For s = 0, 1 or 2 appends the lower 32 literal bits determine whether a full short match survives. If it does, the required countdown is max(159−n−s, 0). For n ≥ 64, subtract 32+s from the stored long countdown with saturation. Otherwise a first mismatch at positions 30 through 62 or a sentinel at 63 supplies n. If n < 30, the full short case is impossible. A partial match marks the upper bit. A [standalone word proof](audit.md) covers all three supported offsets. Three appends are outside the contract. Only static MODE values 0, 1 and 2 are used and proved in this transformed slice. Use the original implementation for projection-only.

For the [competing 71-bit design](extra.svh), the extra seven bits hold the short countdown when the literal low 32 match and 127 otherwise. Reset gives zero for saturated zeros. A one-step update decrements a surviving full match. Two appends starting at length 31 enter the full class on the first append and end at 126 if both continue. A first full match on the second append ends at 127. This avoids reading the long age or a mismatch priority tree to compute a new short age. It uses 231 more logical bits across 32 saved records and one live word. The [storage audit](../checkpoint/README.md) measures the cost with the actual backup file. Its registered read path is a separate timing stage.

## Checks and reproduction

[Build script](build.py) extracts the same SoomRV cone as the ordinary design. Six SAT checks compare both the RTL and the resulting mapped cells with the ordinary update and both key vectors, for arbitrary binary words, PCs and control inputs. [Redundant counter script](redundant.py) adds two checks against the reference joint design with its extra state derived consistently on input. It also checks that the extra state remains consistent on output and at reset. This verifies a logic transformation. Full-core runs use the original functional implementations.

Using the [pinned setup](../encoding/README.md) with the same SoomRV root in SOOM, run here with fresh, absolute scratch paths. Each mapping loads the pinned cell library and LEF or downloads them with digest checks.

```bash
src=$PWD
mkdir "$Z/shared" "$Z/counter" "$Z/out"
(cd "$Z/shared" && python3.12 -B "$src/build.py" "$SOOM")
(cd "$Z/counter" && python3.12 -B "$src/redundant.py" "$Z/shared")
python3.12 -B report.py "$Z/shared" "$Z/counter" "$Z/out" | cmp - summary.csv
python3 -B report.py | cmp - summary.csv
```

The last check is offline and checks the archived proof and mapping logs. The full mapping run also checks that the netlists have no sequential cells or unknown input connections. Proof claims depend on the specified binary cell models.
