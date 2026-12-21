# One packet changes another branch's provider

This [post hoc test](PLAN.md) uses all eight subsets of three groups of fetch blocks under each of two histories. It changes the 32-bit bank's read and training inputs. It retains all other tables, predictor sizes and 64-bit history updates within each series. A mask bit of 1 enables the projection for block 0x1880, 2 for 0x18d0, and 4 for everywhere else. In the short series, mask 0 is long-only and mask 7 is joint. In the local series those endpoints are raw and projection-only. Both sets of endpoints reproduce the nine-program controls.

| Long word | Enabled blocks | Cycles | Errors at 0x188c | Errors at 0x18dc | Total errors |
|---|---|---:|---:|---:|---:|
| Encoded | None | 177,211 | 779 | 155 | 1,233 |
| Encoded | 0x1880 only | 173,212 | 573 | 36 | 905 |
| Encoded | 0x18d0 only | 177,211 | 779 | 155 | 1,233 |
| Encoded | All | 173,206 | 579 | 36 | 905 |
| Raw | None | 177,260 | 791 | 151 | 1,236 |
| Raw | 0x1880 only | 174,582 | 689 | 34 | 1,009 |
| Raw | 0x18d0 only | 177,165 | 777 | 148 | 1,228 |
| Raw | All | 173,859 | 622 | 33 | 951 |

[All arms](results.csv) · [Reconstructed alias](alias.csv) · [Training logs](events.tar.xz) · [Independent site and source checks](../independent/README.md)

For the encoded long word, switching only 0x1880 leaves the later address, saved training history, row and tag identical at every logged update of 0x18dc. Yet all 119 changing answers there move from longest-bank taken to the 8-bit-history bank's not-taken vote. All are corrections. All have reconstructed 64-bit bank row 204 and tag 213. In the two observed blocks the earlier byte test hits this key 129 times, always taken, and the later block-length test hits it 129 times, always not taken. Before intervention the saved provider is the longest bank 119 times at each, afterward zero at each. The local series yields 117 analogous corrections with the base predictor taking over. The [verifier](verify.py) reconstructs the 32-bit row and tag of all 695,184 updates. The [alias check](alias.py) computes the long key and aligns the two packet streams.

Packet addresses are not instruction addresses. The later test normally uses fetch address 0x18dc after a split. The block filter covers the complete aligned block. We observe saved providers and training operands. The intervention changes the whole table trajectory, including miss-driven allocations and timing. It establishes a cross-block effect without isolating the precise allocation event or any single counter as its unique cause. Both raw and joint miss all 30 actual taken outcomes at 0x18dc. Their 115-error difference is entirely false positives. See the [alternative tag control](../rotate/README.md) and [data sensitivity](../perturb/README.md).

## Reproduction

Use a separate exercise build with the [standard setup](../core/README.md). NINE is the new input batch.

```bash
EXTRA_PATCH="$PWD/patch.py" bash ../core/build.sh "$Z/v11"
python3 -B run.py "$Z/v11/obj_dir/VTop" "$NINE" "$Z/cobs"
python3 -B pack.py "$Z/cobs" "$Z/events.tar.xz"
python3 -B verify.py | cmp - results.csv
python3 -B alias.py | cmp - alias.csv
```
