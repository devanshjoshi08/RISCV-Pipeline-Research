# Recovering folded path history from periodic snapshots

An independent mathematical and combinational screen on XiangShan commit 1b10e2b0. Generic logic mapping shows a size trade-off. Latency, energy and sustained port service remain unverified.

## Real comparator

[Default frontend](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/FrontendParameters.scala#L27-L63) and [FTQ](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/ftq/FtqParameters.scala#L22-L27) give one prediction per group and 64 queue slots. [PHR parameters](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Parameters.scala#L20-L44), [hash](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Helpers.scala#L60-L68), [advance](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Helpers.scala#L97-L107) and [outgoing pairs](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Bundles.scala#L184-L209) define a two-bit shift with a 15-bit XOR overlay on taken blocks. [Fold union](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/Parameters.scala#L90-L103) and [width rules](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/Types.scala#L37-L142) over [TAGE](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/tage/Parameters.scala#L23-L38), [ITTAGE](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/ittage/Parameters.scala#L23-L32), [uTAGE](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/utage/Parameters.scala#L23-L30) and [SC](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/sc/Parameters.scala#L23-L29) produce 33 distinct folds totaling 326 bits.

The existing [metadata](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Bundles.scala#L98-L105) supplies pointer and low 13 bits. [Raw rotation and pending bypass](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Phr.scala#L45-L86) support [redirect](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Phr.scala#L216-L223) and a distinct [training path](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Phr.scala#L349-L372). [Training trigger](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/Bpu.scala#L645-L646) uses train.fire even though the interface says commit. The [train cache](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/ftq/Ftq.scala#L454-L508) and [resolve queue](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/ftq/ResolveQueue.scala#L106-L140) preclude assuming ordered arrival without proof. [A two-block test](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/test/scala/xiangshan/frontend/bpu/PhrGroupTest.scala#L120-L134) motivates a stress configuration in addition to defaults. See [related work](../fold.md) including [BADGR](https://pharm.ece.wisc.edu/papers/badgr_iccd16.pdf) and [US20230315475A1](https://patents.google.com/patent/US20230315475A1/en).

## Construction and checks

Let X be the raw path history and L its low 13 bits. Its stable suffix X >> 13 advances by two bits with incoming pair ((L << 2) XOR hash) >> 13. No shift occurs on a nontaken block. The effective suffix lengths above 13 are 3, 4, 16, 19, 43, 96, 198 and 384. Across eight shifts, every outgoing pair plus every new pair lies in 16-bit words at offsets {0,1,2,3,6,12,13,24} from the current group. These are the taps needed by the regular update over the group. Keeping an entire group readable and retaining it for recovery still costs storage and read paths.

At the first phase, strip L from each existing long fold by XOR and rotation. Save the suffix folds with lengths 96, 198 and 384 as one 108-bit row. At phase d, rotate by 2d, XOR in the new bits and XOR away the expired bits at their length-specific rotations. Restore the low portion using the target metadata. All shorter folds derive directly from the same words. Adding offsets 4 and 5 makes the first 96 stable bits contiguous, reducing the row to 72 bits. One more outgoing pair per length supports immediate correction even at phase seven.

[phr.py](phr.py) checks 14,144 basis states including correction, 24,000 random logical cycles, 23,998 live training reads, 934 redirects, 68 corrected taken final lanes and 631 dual emissions crossing a group. Directed cases hit every starting phase at live ages 64 and 66. [Counters](checks.csv) include logical overlap only. Single-row information given the low patches has rank 201 for eight prestates, 207 including all outgoing pairs. These ranks assume arbitrary stable bits and exclude external ring side information.

## Banking limit

For a frame S translated cyclically over N positions, two words can share a static, one-word, single-read bank iff their difference never occurs in S−S modulo N. [Enumeration](banks.csv) finds the only missing distance for 32-offset NG and 10-offset XS is N/2. The eight-offset XS also disallows any pairwise conflict-free triple. Antipodal pairing gives tight minima of 71 two-word banks for NG and 17 for XS. For two adjacent cold group requests the union with the shifted frame has every difference. With no bypass, caching, wider ports, replication, staging or stalls, even one such pair needs one bank per word. This is a worst-case constraint, with no assumption about incidence. If only physical group index is available and ℓ consecutive groups remain live, any anchor color serves at most floor(N/ℓ) occurrences. The NG 142-word ring needs 18 colors at ℓ=17 and XS 34 words need 12 at ℓ=10. An independent counter can change that constraint.

Generic difference and placement methods have precedents in [Darte et al.](https://perso.ens-lyon.fr/gilles.villard/BIBLIOGRAPHIE/PDF/DarteSchreiberVillard.pdf) and [TraceBanking](https://www.csl.cornell.edu/~zhiruz/pdfs/tracebank-fpga2017.pdf). [Banked register files](https://scale.eecs.berkeley.edu/papers/bankedreg-isca2003.pdf) address routing and conflicts. [Seznec](https://www.cs.cmu.edu/~18742/papers/Seznec2011.pdf) addresses predictor interleaving. [LaForest and Steffan](https://fpgacpu.ca/publications/FPGA2010-LaForest-Paper.pdf) discuss multipumping and frequency. The narrower candidate is reuse of aligned raw update taps for simultaneous speculative rollback and later training. No confirmed novelty claim.

## Combinational screen

[Mapped counts](cones.csv) cover one prestate read yielding 326 bits plus 16 outgoing bits. All 3,930 random vectors spanning legal pointers passed Icarus and post-map LUT replay. All input data bits are register outputs and the 13-bit low patch is available. The generic LUT model has zero wire delay and no fanout penalty.

| XS layout | Readable data bits | LUT6 | Depth |
|---|---:|---:|---:|
| Circular raw reference | 532 | 2,663 | 7 |
| Ideal relative shift, age 0…66 | 532 | 2,522 | 6 |
| Raw 34×16 aligned | 544 | 2,681 | 7 |
| Wide rotate, 108 / 72 anchor | 1,840 / 1,408 | 2,265 / 2,156 | 7 / 7 |
| Preselect 17×2, 108 / 72 anchor | 1,840 / 1,408 | 2,175 / 2,253 | 8 / 8 |
| Captured 213-bit × 12 rows | 2,556 plus forward ring | 1,671 | 6 |

The preselect uses both modulo 17 and modulo 12 decodes on the same read. A different layout, predecoded metadata or custom cells can change these results. The [MUX-only rotation search](steer.csv) and [constructed logic estimates](topology.csv) omit decode, placement and variable fanout. They overstate the banked advantage. The ideal relative reference assumes age already supplied and ignores continuous shift and rollback. The captured row includes 108 anchor, 43 short, 14 inserted and 48 expiring bits and assumes all requested fields already available. Its forward ring is excluded from read inputs. No cone charges data writes, concurrent readers, initial fill, subsequent corrected update, array or control timing. Peak mapped fanout reaches 639. No physical timing win is established.

## Replay

Run inside this directory with Python 3.12, Icarus Verilog and Yosys 0.72 fef57373c. The last two commands use Icarus plus a local YoWASP executable installed under ../.work/steering/synth or an absolute YOSYS environment override. Generated Verilog, vectors and maps remain in ../.work/steering/.

```sh
python3 -B phr.py > checks.csv
python3 -B banks.py > banks.csv
python3 -B nets.py
uv venv --python 3.12 ../.work/steering/synth
uv pip install --python ../.work/steering/synth/bin/python yowasp-yosys==0.72.0.0.post1310
python3 -B readcone.py > cones.csv
python3 -B checklut.py
```

