# When a 17-bit TAGE key can separate a periodic family

**The narrow result is a repair of two specific dependencies in SoomRV's 32-outcome bank.** At one fixed address, Literal distinguishes 32,768 keys for 131,072 template and clipped-length pairs. Spread doubles that count. Complete doubles it again using an existing tag coordinate. The parity constraint also appears in a different published TAGE implementation, although the other dependency changes. The combined index and tag criterion itself has an explicit precedent in cache design.

## Closest prior work and objections

| Precedent | What it already establishes |
|---|---|
| [Vandierendonck, Manet and Legat, DATE 2006, p. 3, Eq. 5 and following discussion](https://www.cecs.uci.edu/~papers/date08/PAPERS/2006/DATE06/PDFFILES/03E_4.PDF#page=3) | **The strongest objection to broad mathematical novelty.** The authors require the combined cache set index and tag to be bijective and use the trivial intersection of two null spaces to justify tag choices. Applying that test to restricted branch histories uses the same linear algebra. A cache must distinguish all address blocks, while this predictor can intentionally merge histories outside a selected domain. |
| [US9342462B2, Figs. 13–16](https://patents.google.com/patent/US9342462B2/en) | Sparse binary matrices with limited XOR fan-in already serve as hardware lookup functions. Figure 13 even uses 32 input and nine output bits. This addresses general lookup hardware and supplies no joint TAGE row and tag claim for this history family. |
| [Ma, Gao and Zhou, IEEE TC 2006](https://hzhou.wordpress.ncsu.edu/files/2022/12/br_index.pdf#page=1) and [Seznec et al., Alpha EV8, §§7.3–7.5](https://users.cs.utah.edu/~rajeev/cs7810/papers/seznec02.pdf#page=7) | Branch tables already adapt cache indexing ideas and use customized XOR inputs and permutations to reduce interference. Simple functions can be competitive. A different wire choice alone makes a weak novelty claim. |
| [BOOM TAGE documentation, discussion after Listing 2](https://docs.boom-core.org/en/latest/sections/branch-prediction/backing-predictor.html), [BADGR, Fig. 3 and GHR folding](https://pharm.ece.wisc.edu/papers/badgr_iccd16.pdf#page=3) and [US20230315468A1, Fig. 2](https://patents.google.com/patent/US20230315468A1/en) | Column parity, incremental folds, periodic cancellation and different fold widths for tag generation are established techniques. Two different fold widths can reduce particular cancellations while leaving a linear relation on the combined tag. [XiangShan's TAGE-SC documentation](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/frontend/BPU/TAGE-SC/) lists a 32-event bank with different index and tag widths. Widths alone cannot determine the joint rank. |
| [Cai, Deshmukh and Patt, ISCA 2025, Figs. 4–5 and §4.2](https://hps.ece.utexas.edu/pub/cai_ahead.pdf#page=5) | **The strongest TAGE-specific alternative found.** Their two-tag predictor uses a five-bit secondary field to select among possibilities for the history missing from an ahead prediction. This is precedent for distinguishing 32 cases with extra history information in a tag. Their extra stored field and missing intervening history differ from reusing a parity relation for a known periodic suffix. |
| [Srinivasan et al., Neuro-PPM, p. 5](https://jilp.org/vol9/v9paper8.pdf#page=5), [US8904155B2, Figs. 3–4](https://patents.google.com/patent/US8904155B2/en) and [US7428632B2, Fig. 3](https://patents.google.com/patent/US7428632B2/en) | Hashing counts of runs, injecting iteration information into history and representing repetitions beyond a short pattern each have precedents. The distinguishable input here combines an oriented 12-bit template with the first break in its recurrence, clipped at position 63. |

This targeted paper, patent and source search covered folded-history parity, periodic cancellation, branch-table indexing, joint tag and index rank, perfect hashing, run counts and secondary tags. It found no disclosure of the exact two changes below for this bank and domain. That is a limited technical finding. It establishes neither priority nor patentability. See also the [broader history review](PRIOR.md).

## What is proved for SoomRV

Use the [pinned SoomRV row and tag equations](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L54-L81) with the [per-bank history-width correction](../encoding/README.md). Write `F_b(x)` for the fold that XORs each input bit `j` into position `j mod b`. For a fixed PC, remove the constant PC contributions. The row is `F_8(x)`. The tag is `F_9(x XOR rotr32(x,1))`. Every input bit occurs twice in the circular differences, so tag parity is zero. This bounds the joint rank over GF(2) by 16 for arbitrary 32-bit inputs. Even a nonlinear preprocessing function feeding these same equations reaches at most 65,536 keys at that PC.

The [experiment](../spread/PLAN.md) uses the marker-free raw-history projection with bit zero newest. Require `x[31:12] == x[19:0]`. Take `p = x[11:0]` and let `n` be the first mismatch between positions `j` and `j−12` starting at 32, capped at 63. Set `d = 63−n`. All 4,096 phase words count, including those with shorter least periods. All 32 distances are possible for every phase word by repeating it through `n−1` and flipping position `n` when `n < 63`. Position 63 itself is immaterial. The domain consists of 131,072 equivalence classes of binary histories. No execution at a single PC need encounter every class.

Write `T` for `p` repeated and truncated to 32 bits. On this domain the [two edits](../spread/patch.py) are affine in the 17 bits `p,d`. In the table, a kernel vector is a difference encoded as `p XOR (d << 12)`. The constant `0x60` and fixed PC disappear when taking differences.

| Readout | Transformation | Joint rank | Basis of invisible differences |
|---|---|---:|---|
| Template only | `T`, with distance held fixed | 11 of 12 | `0x00fff` |
| Literal | `T XOR ((0x60 + d) << 24)` | 15 of 17 | `0x00fff`, `0x07e9e` |
| Spread | Move the XOR of `d[2]` from position 26 to 31, preserving both raw bits | 16 of 17 | `0x00fff` |
| Complete | Also XOR `p[0]` into tag bit zero on eligible histories | 17 of 17 | None |

The all-ones template difference vanishes in four copies of each row lane and in every adjacent difference. After Spread this is the sole ambiguity. The extra term makes the parity of the history part of the tag equal to `p[0]`, which toggles between those complements. Any one phase bit added to any one tag coordinate would split that pair. This uses a redundant **relation**. No individual tag wire was constant.

Moving one mask bit changes a single input column. Adding one tag XOR changes a single output row. Each edit can raise rank by at most one, so neither type of single edit suffices starting from Literal. That lower bound applies only to these rank-one edits. With arbitrary replacement, splitting `p,d` directly into eight row and nine tag bits would trivially give a bijection. The engineering constraint is to retain the existing bank and the native mapping elsewhere. Both lookup and training use the eligibility gate. No extra persistent history or tag storage is required. The gate, signal routing and logic on both ports still have a cost.

## A second implementation with a different dependency

The pinned [gem5 v25.1.0.0 base predictor](https://github.com/gem5/gem5/blob/7a2b0e413d06c5ce7097104abef3b1d9eaabca91/src/cpu/pred/tage_base.cc#L151-L161) initializes two tag folds of widths `b` and `b−1` on the same history window. Its [fold update](https://github.com/gem5/gem5/blob/7a2b0e413d06c5ce7097104abef3b1d9eaabca91/src/cpu/pred/tage_base.hh#L87-L120) rotates the compressed word and XORs in the entering bit and out the departing bit. Both folds therefore track the same parity from zero initialization. [The base tag expression](https://github.com/gem5/gem5/blob/7a2b0e413d06c5ce7097104abef3b1d9eaabca91/src/cpu/pred/tage_base.cc#L209-L236) combines the PC with `F_b(x) XOR (F_{b−1}(x) << 1)`. The shift retains every bit of the narrower fold. The two parities cancel. At fixed PC, at most half the nominal tag values are reachable from this history contribution.

This is an inference from the cited code. It assumes binary inputs, matching windows and consistent fold state. It does not extend automatically to subclasses, different tag mixing, paths that contribute to a tag, truncating shifts or all TAGE predictors. For the row analysis also hold the path contribution constant.

As a controlled algebraic substitution, use the gem5 base equations with the same 32, 8 and 9 widths as SoomRV. This is a hypothetical configuration. The template rank is **12**, Literal **16**, Spread **16** and Complete **17**. Literal's sole ambiguity is `0x07e9e`, whose phase bit 0 is zero and phase bit 1 is one. Adding phase bit 1 to tag bit zero would already suffice without moving a distance bit. Thus the parity limit transfers, while the need for both edits depends on the native fold.

## Replay

Run the following with Python 3.10 or later. The impulse covers insertion, each position and expiration for the two sample gem5 folds. Binary linearity then covers arbitrary streams from zero. The printed ranks are for raw inputs, templates, Literal, Spread, Complete and the alternative correction on Literal, in that order. This check models the equations independently of the RTL and simulator.

```python
def fold(x, b):
    v = 0
    for j in range(32):
        v ^= ((x >> j) & 1) << (j % b)
    return v

for b in (8, 9):
    comp = 0
    for t in range(33):
        v = ((comp << 1) | int(t == 0)) ^ (int(t == 32) << (32 % b))
        comp = (v ^ (v >> b)) & ((1 << b) - 1)
        assert comp == fold((1 << t) & 0xffffffff, b)

def key(x, gem):
    row = fold(x, 8)
    tag = (fold(x, 9) ^ (row << 1) if gem else
           fold(x ^ ((x >> 1) | ((x & 1) << 31)), 9))
    assert tag.bit_count() % 2 == 0
    return (tag << 8) | row

def rank(cols):
    basis = {}
    for v in cols:
        while v:
            pivot = v.bit_length()
            if pivot not in basis:
                basis[pivot] = v
                break
            v ^= basis[pivot]
    return len(basis)

def image(cols, diff):
    v = 0
    for j, col in enumerate(cols):
        if (diff >> j) & 1:
            v ^= col
    return v

for gem in (False, True):
    raw = [key(1 << j, gem) for j in range(32)]
    phases = [key((0x1001001 << j) & 0xffffffff, gem) for j in range(12)]
    literal = phases + raw[24:29]
    spread = literal.copy()
    spread[12 + 2] = raw[31]
    complete = spread.copy()
    complete[0] ^= 1 << 8
    alternative = literal.copy()
    alternative[1] ^= 1 << 8
    assert image(literal, 0x07e9e) == 0
    assert image(spread, 0x1567f if gem else 0x00fff) == 0
    r = [rank(v) for v in (raw, phases, literal, spread, complete, alternative)]
    assert r == ([16, 12, 16, 16, 17, 17] if gem else [16, 11, 15, 16, 17, 16])
    print("gem5 formula" if gem else "SoomRV", r)
```

## Scope of full utilization

Every row has 512 distinct possible tags across the eligible family. [A SoomRV bank](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TageTable.sv#L49-L91) still holds one tag per row, for 256 resident entries. Spread and Complete choose identical rows for identical inputs. Distinct tags may still contend for the same row.

At a given PC, every native joint key has `2^16` raw 32-bit preimages by rank 16. Only `2^12` low words in total satisfy the template test. Consequently every native key has at least one ineligible preimage. Complete leaves those ineligible words unchanged, so exactly half the eligible classes still share a key with an ineligible word at that PC, precisely those with `p[0] = 0`. Across PCs the eligible family covers the entire key space anew at each PC. The result concerns distinguishability within the selected family, with no guarantee about capacity, traffic distribution, replacement or prediction quality. See the [separate enumeration and hardware checks](../spreadcost/README.md).
