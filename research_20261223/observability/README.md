# How much recent history reaches a tagged component?

The [pinned CBP-NG example](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h#L1063-L1098) uses a 23-bit folded history C and a 10-bit row index. The history term is initially C xor (C >> 10). Folding the result again by XOR of shifts 0, 10, 20 leaves only C's low ten bits since C >> 30 is zero. This statement concerns the history contribution with the PC and path held equal. Both skewed addresses and the 14-bit tag must also coincide.

Number raw bits by age a from zero (newest). A single changed bit enters the two tag folds as bit a mod 13 and bit 1+(a mod 14). The first cancellation run is 14 through 25. Age 13 is a useful trap. XOR of bits 0 and 14 looks canceled after the first shift, but the bit at 14 remains and the next right shift by 12 injects bit 2 before masking. Accordingly the first **jointly** invisible run is 14–22. Recent history arrives in groups of five bits, with the direction mixed into the oldest of those five. A single symbol differing entirely within ages 15–19 leaves no TAGE index or tag difference.

[Direct differential check](probe.cc) runs against the unmodified source at SHA-256 f1d932a82054a430be46a79c172c721b1368e8b2f0c2e28aca0c8cf0eab548fb. Insert a single pulse into its folded-history update routines and compare actual Tagepred addresses and tags with a zero stream. Check analytic bit contributions at all ages on **every** table and both ways, including exclusion at window boundaries. This is a local property of a predictor's history representation. It does not cover the statistical corrector, loop structures, update ordering or accumulated training state.

- Of the 5,000 raw ages, 206 have no effect in any window still covering them. Twenty complete five-bit events and three pairs of consecutive events have this property. The first 23 raw columns have binary rank 14 out of the 24 total key bits. The [two older references](old.py) have no jointly invisible singleton within 3,000 ages, though tags alone do lose information. They use a single index fold and their path encoding differs. Their unrelated invalid shift count is guarded for this check.
- A legal AArch64 conditional at 0x1004 can either skip a single ordinary instruction to 0x100c, or fall through to 0x1008 and join the same stream. The successors have equal high bits above bit 2, leaving identical path history. Three more not-taken branches later, both choices produce the same keys in all tables, while the statistical corrector's separate GH is different. Longer skips can affect path history even if GHR contributions cancel. [Summary](results.txt).
- An [independent lane](../branches/checkpoints.md) identified the cancellation first. Its initial source changes did not improve corrected accuracy. In the seven-case screen an opposite prior outcome distinguishable purely through the omitted raw bits was uncommon at the provider. This does not imply a broadly useful attack on mispredictions. Designs with intentional sparse history and interleaved table hashing need generalization checks, see [sparse correlations](https://arxiv.org/abs/2207.14033) and [XiangShan's design](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/frontend/BPU/TAGE-SC/).

Run from the research directory. For the older controls provide CBP_SRC containing both [pinned legacy files](../stability/build.py).

```sh
sh observability/run.sh
python3 -B observability/old.py
python3 -B observability/measure.py >observability/results.txt
```
