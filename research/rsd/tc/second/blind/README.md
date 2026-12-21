# Confirmation of a shorter history readout

[Fixed plan](PLAN.md) · [Eligible inputs](../finalapps/README.md) · [All runs](results.csv) · [Contrasts](summary.csv) · [Loop votes and drops](counts.csv) · [Independent audit](../independent/BLIND.md)

**A small benefit survives the matched comparison. The same design loses to a stronger loop control.** After choosing the [literal readout](../quant/README.md) from the nine and COBS variants while the earlier 45 were still running, we froze its comparison with raw history under the full loop override. The independent input selection admitted all eight candidates. Each configuration executed the same 4,897,756 instructions, with 947,863 conditional branches at 450 sites. All 120 logs passed, including the independent native build. A second scorer reconstructed the 36 shared comparisons.

| Literal with full override relative to | Mean cycles | Faster / tied / slower | Direction error change |
|---|---:|---:|---:|
| Full override with raw history, primary | −0.01787% | 4 / 3 / 1 | −52 |
| Exit-only with raw history | +0.09093% | 3 / 1 / 4 | +302 |
| Ordinary native TAGE | +0.04828% | 4 / 1 / 3 | +186 |
| Full override with joint encoding | −0.13502% | 6 / 1 / 1 | −322 |

The mean uses equal weight per program on log cycle ratios. The primary saves 625 cycles summed across programs. Its median is −0.01240%. Removing any one program retains the sign. Removing FastLZ and rectpack together reverses it. Only 0.01788% more clock period erases the geometric mean benefit. [Slice estimates](../quantcost/README.md) cannot resolve that margin in a processor. The eight programs are small, deterministic RV32 tests. Changing timing, inputs or application mix could outweigh the result.

After these results became visible we added a [comparison under exit-only](../exits/README.md) and an [intervention on FastLZ](../fastlz/README.md). Neither provides independent confirmation.

## Reproduction

Use absolute paths in a fresh scratch tree. Get FINAL from [the supplemental build](../finalapps/README.md), the ordinary and native builds from [core](../core/README.md), v10 from [loop](../loop/README.md), and Q from [the readout runs](../quant/README.md). PACK is an empty directory. Run inside this directory.

```sh
set -eo pipefail
bash run.sh "$FINAL" "$Z/blind" "$Z/native" "$Z/normal" "$Z/v10" "$Q/ordinary" "$Q/loops"
python3 -B verify.py pack "$Z/blind" "$PACK"
for k in results summary counts; do python3 -B verify.py "$k" | cmp - "$k.csv"; done
```

The final loop rebuilds the tables from the checked-in archives. Compare each freshly packed archive against its namesake here, unpacking logs before comparison if the compressor differs.
