# Independent lossless BF16 check

The [compression screen](../frontier/quant/findings.md) counts feasible exponent tiles. Here a separate Python encoder chooses high pivots and emits actual bytes in 704-byte packets with a six-line spill for exceptions, including its index. A reader decodes each tile in a seeded random order. Each reconstructed block must equal the original bytes. Tests include all 65,536 bit patterns and segment boundaries. This checks representation and random access, excluding implementation timing and tensor-level layout metadata.

| Sample | Tiles | Direct | Out of range | Over capacity | Inconsistent | Packed upper bound | Bits per word |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pilot | 12,800 | 12,708 | 7 | 62 | 23 | 12,731 | 11.043125 |
| Held out | 15,360 | 14,755 | 6 | 571 | 28 | 14,783 | 11.236328 |

All original per-slice counts matched and 14,417,920 BF16 words reconstructed. The Q14 layer 4 down projection accounts for 509 fallback tiles. Layout sensitivity and the low cost of simpler alternatives preclude a storage superiority claim. After staging [the two panels](../frontier/quant/) run these commands from the research directory. Compare the input and encoded payload hashes in [pilot](bf16_check.csv) and [held out](held_check.csv).

```sh
python3 -B decode/check_bf.py
python3 -B decode/check_bf.py held
```
