# Shortest single preset experiments

Under the [current-key contract](README.md), **every 56-input word distinguishes all states when observing the full row. Every 47-input word does so with the full row and tag.** Both lengths are sharp. Length counts appended bits, so a length-`L` experiment observes `L+1` keys. A word distinguishes all states if the complete observed sequences are different for every pair of starting states. This requirement is stronger than allowing a different input word for each pair.

Write old history positions from 0 (newest) through 63. Let `u₁,…,uₜ` be common chronological inputs. At time `t`, an original raw bit at position `j` has moved to position `j+t` if still in range. The [updater invariant](../encoding/invariant.sv) guarantees that the newest 56 bits stay literal and the newest 63 can be recovered. A full match recodes positions 56 through 62, so one must keep raw and encoded positions distinct.

## Row alone

If two states agree in their low 56 bits, their high byte is determined by the observed row. Each bit of that byte contributes to a distinct row position. Otherwise let `i<56` be their newest difference. Append any `56−i` bits. The new low 56 bits are equal. The new states differ because raw bit 56 differs and is recoverable. The rows must therefore differ. This proves sufficiency.

For necessity, fix any 55-input word. Construct two raw histories differing only at positions **0 and 8**. In the first set

- `x[0] = u₁₂` and `x[8] = 1−u₅₂`,
- `x[1] = 1−u₁₁` and `x[13] = u₁₁`.

Set the other bits to zero and flip positions 0 and 8 in the second history. Both are attainable literal states. Through time 10 the common mismatch at original positions 1 and 13 stays inside the low 56. From times 11 through 54 the bit at position `t+1` is the original position 1, opposite the new bit at `t−11`. The encoding is therefore literal throughout.

At time 55 the second history fails the low-56 test since its original position 0 is opposite `u₁₂`. The first may pass. In that case it fails at position 56, whose bit is opposite `u₁₁`. Its marker at 63 equals `1−u₅₂`, precisely its shifted original bit 8. Thus both encodings still equal their raw words. Their difference at each time consists of two positions spaced by eight. The row cancels them. Every candidate word of length 55 fails on some pair, which also rules out all shorter words by extension.

## Row and tag

Use the [native SoomRV hash](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L54-L81), excluding the common PC terms. Differences are XORs. A position `j` contributes to row coordinate `j mod 8` and to tag coordinates `j mod 9` and `((j−1) mod 64) mod 9`. At `j=0` these two tag contributions cancel. The wrap matters.

**Rank.** On positions 48 through 63 a zero row requires two identical bytes. Place the first byte at residues 48 through 55 modulo nine in a nine-coordinate vector `v`, leaving one zero coordinate. Let `S` shift residue indices down by one. The second byte contributes `Sv` before the adjacent difference. The tag is `(I+S)(v+Sv) = (I+S²)v`. A two-step shift on nine coordinates has one orbit, so a zero tag forces `v` constant, hence zero. Consequently the highest 16 positions have rank 16. The low 48 bits together with the key uniquely determine the encoded word.

**Why 47 inputs suffice.** Define `Dₜ` to have ones on `t,…,t+7` and `t+9,…,t+16`. For `1 ≤ t ≤ 47` it has zero key. Each block covers every row coordinate, and corresponding positions are nine apart so their tags agree.

Suppose the keys agree through time 47. A newest initial difference at `i ≥ 48` contradicts the rank argument immediately. A newest difference with `1 ≤ i ≤ 47` reaches position 48 after `48−i ≤ 47` inputs. There the low 48 agree and bit 48 still differs. The only remaining possibility is a difference at position zero.

At time 47 the low 48 bits then differ only at 47. By rank the entire encoded difference must equal `D₄₇`. Work backwards. If the difference at time `t+1` is `Dₜ₊₁`, positions 1 through 55 there are literal copies of positions 0 through 54 at time `t`. In particular the low 48 at time `t` differ as in `Dₜ`. Uniqueness forces the whole difference to be `Dₜ` down to time 1.

At time zero the low 55 bits therefore differ as in `D₀`. Its row cancels, but its tag has ones at 0 and 8 because of the wrap at position zero. The only nonzero extra difference confined to positions 55 through 63 preserving a zero row is the pair 55 and 63. This adds ones at tag positions 1 and 8. Neither option clears the tag. This contradiction proves sufficiency for every common input word.

**Why 46 inputs fail.** For any such word choose histories differing by `D₁`. Set common old positions 0, 9 and 21 to `1−u₁₂`, 0 and 1 respectively. These positions are outside the support of `D₁`. All other bits in the first history can be zero. Through time 11 the mismatch at 9 and 21 remains in the low 56. From times 12 through 46 the original position zero opposes `u₁₂` twelve places newer. Both histories remain literal and their differences are `D₁,…,D₄₇`. Hence their observed keys agree throughout.

## Checks

Run `python3 -B horizon.py`. [The script](horizon.py) enumerates the rank calculation, 47 translated differences, 512 possible corrections at time zero and 8,192 witness checks per interface. The row tests include all 4,096 periodic prefixes and tampered versions. The key tests repeat each 46-input prefix twice because the tampering comes later. The proof handles arbitrary words. These finite checks support the arithmetic and indexing. They cannot substitute for the universal argument.
