# COBS input sensitivity with fixed code and addresses

Thirteen functional references passed. The control reproduces the original COBS ELF, ROM, hex, trace and final-register files byte for byte. The twelve other images change only two constant data arrays. All 13 have the same 2,744 instruction bytes and 41 executed conditional sites. All 13 ordered streams of retired conditional PCs and directions differ.

The [selection record](SELECTION.md) fixes data construction, seeds and inclusion before new measurements. No predictor outputs were used to choose, generate or functionally verify inputs. The final section examines archived observations after the batch was frozen. These are input perturbations of one executable. They do not add independent programs to the evaluation.

## Fixed layout

| Symbol or section | Start | Bytes | Treatment |
|---|---:|---:|---|
| .text | 0x1000 | 2,744 | Identical |
| expected | 0x1ac8 | 5,131 | Re-encoded reference frame |
| source | 0x2ed4 | 5,120 | Input payload |
| decoded | 0x800000f8 | 5,120 | Same RAM buffer |
| answer | 0x800014f8 | 5,131 | Same RAM buffer |

The [generator](generate.py) starts with the original [newapps](../newapps/README.md) ELF and ROM. It produces separate copies with a byte-for-byte check outside the two arrays, compares all defined symbols, reconstructs ROM from the patched ELF with objcopy, and checks program segments and hex packing. The control also checks the original frame against a new running-block encoder. No recompilation, relinking or relocation takes place. The code SHA-256 in [checks.csv](checks.csv) is common to all cases.

## Functional distinctions

Each case makes three encode and decode passes, with the original final checks. The data lengths and ten full 254-byte payload chunks stay fixed. A run length divisible by 254, including zero, leaves an empty code block at a separator. The final run is nonempty and below 254 in this set.

| Cases | Source zeros | Empty code blocks per pass | Instructions | Conditionals |
|---|---:|---:|---:|---:|
| Control | 438 | 44 | 379,500 | 128,548 |
| Permutations 1–4 | 438 | 44 | 379,500 | 128,548 |
| Redistribution 1 | 438 | 72 | 378,660 | 128,464 |
| Redistribution 2 | 438 | 76 | 378,540 | 128,452 |
| Redistribution 3 | 438 | 71 | 378,690 | 128,467 |
| Redistribution 4 | 438 | 77 | 378,510 | 128,449 |
| Text 1 | 90 | 9 | 360,714 | 124,477 |
| Text 2 | 72 | 5 | 359,808 | 124,273 |
| Text 3 | 82 | 11 | 360,198 | 124,375 |
| Text 4 | 62 | 3 | 359,298 | 124,159 |

**Permutations provide the tightest control.** They move complete nonterminal runs, preserving empty runs, all run lengths and the terminal two bytes. Each PC has exactly the same number of executions and taken branches as in the control. Their order changes. Per-site counts and ordered-stream hashes are in [sites.csv](sites.csv) and [structure.csv](structure.csv). The latter hashes each conditional as its four-byte little-endian PC followed by a one-byte taken bit, in retirement order.

Redistributions preserve nonzero bytes in order and change their grouping. Ten distinct runs have one full chunk each, where the control has five runs with two each. The extra empty blocks reduce the dynamic instruction count by ten and the conditional count by one per additional empty block per pass. Only five conditional PCs change counts or taken totals. For a difference of d additional empty blocks summed over all three passes, the [functional audit](qa.py) verifies these exact deltas against the control.

| PC | Executions | Taken | Role |
|---|---:|---:|---|
| 0x19c8 | 0 | +d | Skip zero-length copy |
| 0x19f8 | 0 | +d | Continue payload copy |
| 0x1a0c | −d | 0 | Check source exhaustion |
| 0x1a10 | −d | 0 | Test full-block marker |
| 0x1a44 | +d | +d | Continue after empty copy |

The text fixtures use actual source text from [inih](https://github.com/benhoyt/inih/blob/523093ea012a3591550a676f9d811557a1243ee0/ini.c), [cobs-c](https://github.com/cmcqueen/cobs-c/blob/a0f44d31e243e9c3d605ba9b7fe5e4c30d655384/cobs.c), [minmea](https://github.com/kosma/minmea/blob/c43c9e7c5ed788122a9d8a5445679e1594f8a030/minmea.c) and [CMP](https://github.com/camgunz/cmp/blob/e564b7a06bd39e7ab2f19f9a616a3d268638a88d/cmp.c), in that order. Their NUL delimiters are synthetic, with ten long records up front and shorter lines afterward. They exercise a different zero density and record order. The input construction cannot establish representativeness for field traffic. These bytes remain in scratch alongside [the upstream source pins](../newapps/sources.csv).

## Reproduction

Use the [newapps toolchain and original scratch tree](../newapps/README.md#verification-and-reproduction), including src, work and batch. Set NEWAPPS to its root. The first command checks the stored tables without external dependencies. Run in this folder.

```sh
python3 -B qa.py
out=$(mktemp -d)
python3 -B generate.py "$NEWAPPS" "$out"
python3 -B qa.py "$NEWAPPS" "$out"
```

The [manifest](manifest.csv) follows the earlier batch format with group perturb. The [reference](../inputs/reference.c) retired 4,851,918 instructions including 1,653,856 conditionals. The [Unicorn cross-check](../inputs/crosscheck.c) matched PCs, instructions, destination values, outcomes and final integer registers with the [usual startup misa adjustment](../inputs/README.md). [Replay totals](unicorn.csv) include one supplied CSR value per case. A second Unicorn check stopped immediately before the verifier, matched all encoded and decoded bytes, and separately flipped one output bit. Every clean run returned 0x600d0001 and every corrupted run returned zero. All traces had zero unwritten RAM reads. The output for independent RTL runs is `$out/batch`.

## Post hoc site review

**The benefit is input-sensitive.** In the [archived results](data_summary.csv), joint used fewer cycles on all four permutations and all four redistributions, then more cycles on all four text cases. For joint versus raw the geometric mean cycle changes within those groups are −0.754%, −0.490% and +0.387%. The exact original ordering was unnecessary for a gain on these eight fixed-zero tests. The text fixtures also change the number and spacing of separators and the placement of long runs. They cannot establish which of those changes caused the reversal.

The [read-only review](site_review.py) reconciles every archived SITE record with the functional counts and [per-image error totals](data_results.csv). The table gives joint direction errors minus raw direction errors summed within each group. The control is one case. Each other row is four cases.

| Input family | Encoder byte test 0x188c | Encoder limit 0x18dc | Decoder copy loop 0x19f8 | Remaining sites | Net |
|---|---:|---:|---:|---:|---:|
| Control | −212 | −115 | −7 | +3 | −331 |
| Permutations | −461 | +7 | −41 | +11 | −484 |
| Redistributed | −293 | +2 | −55 | +21 | −325 |
| Text | +102 | +12 | +86 | +9 | +209 |

The original [two encoder sites](data_sites.csv) explain 114 of 209 net added errors on text. The decoder loop adds another 86. All three regress on every text input. With the loop guard active, bothJ minus both adds 97, 12 and 86 errors at those sites, totaling 195 of 204 net added errors. The encoder limit is taken exactly 30 times per case throughout. Its original gain vanishes even in the permutations that preserve every site's execution and taken counts. Counts identify where errors change. They cannot attribute cycles to individual sites. Run `python3 -B site_review.py` here to reproduce these decompositions without launching a simulator.
