# The largest FastLZ saving occurs outside the changed packets

[Intervention plan](PLAN.md) · [Eight masks](results.csv) · [Monitor](patch.py) · [Confirmation audit](../independent/BLIND.md)

At byte PC 6492 (0x195c), the matched full-loop comparison saved 73 direction errors. We gated the readout on both ports by packet start address. Mask bit 0 enables the block at 0x1950, bit 1 enables the rest of fastlz1_compress, and bit 2 enables everything outside the function. The partition uses starts in the ELF range [0x17a0, 0x1a38). This diagnostic was chosen after seeing the errors.

| Enabled masks | Cycles | Direction errors | Errors at PC 6492 | Lookups in block | Training events in block |
|---|---:|---:|---:|---:|---:|
| 0, 1, 4, 5 | 434,330 | 5,593 | 126 | 7,194 | 3,832 |
| 2, 3, 6, 7 | 433,897 | 5,526 | 53 | 7,149 | 3,832 |

The block contains conditional branches at 0x1958 and 0x195c. It never qualifies for the literal change, including during speculative lookups. Enabling the other packets of the function alone reproduces the complete change in the recorded endpoint and per-site statistics. The four masks in each row agree after removal of scope and group diagnostics. Some speculative accesses differ between rows, even at the target. The experiment establishes an indirect effect for this input. It cannot distinguish the precise table entry, speculation path or override responsible. It gives no evidence for a PC-specific policy.

## Reproduction

Use the [supplemental batch](../finalapps/README.md), [core prerequisites](../core/README.md) and absolute scratch paths. Run from this directory. The last command checks the archived evidence independently of the scratch files.

```sh
set -eo pipefail
bash run.sh "$Z/v14" "$FINAL" "$Z/fast"
python3 -B verify.py "$Z/fast" "$PACK/events.tar.xz"
python3 -B verify.py | cmp - results.csv
```
