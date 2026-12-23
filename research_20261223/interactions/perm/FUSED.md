# Stronger direct TLC control

Frozen at 12:22 UTC, after the LSE guard probe. FP16 model, TF32 disabled. [Tile pass](tile.metal) reads FP16 logits directly from the 50,258-column affine output and omits [MASK]. Each of 99 tiles produces three FP32 numbers by computing both raw and tempered sums of exponentials relative to its own maximum. [Sampling pass](tile2.metal) combines the tile masses, samples a tile, rereads just its 512 logits, samples a token, and evaluates the raw confidence for that token. Each pass uses a single SIMD group per tile or row respectively. No full-vocabulary FP32 conversion, CDF, softmax or other temporary matrices beyond the affine output are needed.

At each sampling stage, normalize the tile or token masses and round to a total near 2³⁰. For observed integer masses b with actual total S, draw u uniform in [0,2²⁴) and find the first cumulative sum greater than floor(uS/2²⁴). Use a fresh u for the second stage and the same random inputs across arms. The token sequence follows an exactly defined finite law for fixed computed masses. [Numerical check](tilecheck.py) exposes the masses, reconstructs the conditional CDF as ceil(C·2²⁴/S), and verifies selected tokens, excluded columns, normalization and floating-reference error for 16 rows at each of four initial states. Also compare all logits and marks at widths padded to each multiple of 16 below the dense width. This checks only the sampled rows. The time measurements compare per-step committed position, token and confidence across all arms.

Use the same six passages as before, extending the three short texts deterministically to supply the first 64 tokens. Fresh seed. Test T=256 first, then T=64 and T=128. Check the dense GPU once every 32 events. Guard16 and guard32 check every event until 32 masks remain. On certificate failure use the already-retained full hidden activation and rerun a dense head. If transfer time allows, test two cases at 512 positions as a separate exploratory result. Elapsed time definition, dispatch shuffling, bootstrap and acceptance caveats as in the [primary protocol](BENCH.md). No quality or public implementation equivalence claim.

```sh
shasum -a 256 -c perm/prefused.sha256
sh perm/tilecheck.sh > perm/tilecheck.txt
sh perm/fused.sh 6 772149 tile 256,64,128 > perm/fused.csv
python3 perm/full_score.py perm/fused.csv > perm/fused.txt
python3 perm/fidelity.py perm/fused.csv
```
