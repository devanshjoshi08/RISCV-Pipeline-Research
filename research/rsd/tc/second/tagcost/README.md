# Two final tag bits with the Literal row

The [exploratory control](../tag/PLAN.md) keeps the Literal row on every input. At fixed PC it separates all 131,072 eligible template and distance pairs. Relative to Literal the full serial slice adds **1.64% cell area** and **0.63% maximum grouped delay**. Relative to Complete after its load correction it adds 5.23% area and reduces maximum grouped delay by 5.01%.

| Static build | Cells | Area, µm² | ABC, ps | Grouped read, ps | Grouped training, ps | Updated state, ps |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 1,026 | 1,706.124 | 557.27 | 606.29 | 558.67 | 422.81 |
| Literal bit 31 | 1,481 | 2,039.156 | 966.27 | 1,035.16 | 1,025.24 | 565.06 |
| Spread | 1,411 | 1,946.588 | 999.92 | 1,036.92 | 983.90 | 592.05 |
| Complete, resized | 1,426 | 1,969.730 | — | 1,096.69 | 1,004.01 | 584.61 |
| Two tag bits | 1,537 | 2,072.672 | 978.18 | 1,041.72 | 1,000.68 | 558.90 |

[Comparisons](compare.csv) · [Mapped cost](cost.csv) · [Grouped timings](summary.csv) · [All paths](paths.csv) · [Map log](map.log.gz) · [SAT log](proof.log.gz)

## What changes

Both ports use the [Literal view](../quantcost/README.md) with original 64-bit history and checkpoints. For input x, bit 0 newest, let n be the first position j in 12…63 where x[j] differs from x[j−12], or 64 for a full match. Eligibility requires n ≥ 32. Let s = x[11:0] and d = 63 − min(n,63). On eligibility Literal XORs the high byte of the low word with 0x60 + d. The [two-tag addition](tag.svh) XORs s[0] into bit 0 of the final tag on eligibility. It XORs x[26] and Literal[26] into bit 1 of that tag, supplying d[2] on eligibility and zero otherwise. The tag of the 32-bit bank is the sole change from Literal.

The [enumeration](family.py) checks every s and d at fixed PC. Two-tag and [Complete](../spreadcost/README.md) each change 98,304 assignments from Literal. The same 32,768 pairs retain their Literal keys. The two variants agree exactly when d[2] is zero. When it is one, the variants differ by row XOR 0x84 and tag XOR 0x19a. The [difference proof](family.sv) gives no two-tag collision between different eligible pairs. The [independent derivation](../independent/SPREAD.md) explains the two collision directions in Literal.

At any fixed PC, every possible raw tag has the parity of the address contribution. Among the 65,536 raw keys, each remains reachable after excluding all 4,096 matching 32-bit words. A two-tag eligible key overlaps that nonmatching set exactly when s[0] equals d[2]. Complete overlaps it exactly when s[0] is zero. The four classes in [family.csv](family.csv) each contain 32,768 pairs. Thus the two variants expose different inputs to possible collisions even with the same number of distinct keys. A changed tag can affect replacement under unchanged row assignments. These counts establish no ordering of prediction accuracy.

## Mapping and checks

The [flow](flow.py) reproduces all six [prior maps](../quantcost/cost.csv), gate digests and 402 grouped timing rows. The Complete comparison uses the archived [single-cell correction](../spreadcost/repair.csv) after one original NOR4_X1 exceeded its load limit. Its corrected timing is recomputed from the library, with no post-repair ABC reoptimization. The two-tag map needs no correction. Its worst grouped path runs from ctl[10] to read_keys[66]. The longest ABC path runs from ctl[12] to read_keys[65].

All maps use the same Nangate45 typical library, BUF_X1 driver and 4 fF output loads. The [grouped estimator](../encoding/paths.py) uses a 10 ps transition entering the driver and propagates maximum slew and arrival separately. The slice includes packet control, ordinary and redirected advance, two-append recovery, training history reconstruction, updated state, and read and training keys of all five banks. It omits memory arrays, predictor selection, loop logic, clock paths, placement and wires. The estimates do not establish core frequency.

Seven SAT checks verify mapped gates against static RTL. The [independent output check](check.sv) compares mapped raw, Literal and two-tag with all 210 binary inputs free. It checks recovery and training, reconstructs both Literal keys from an independent suffix scan and confirms the exact tag deltas. The [simulator comparison](compare.sv) extracts the [patched function and both bank loops](../tag/patch.py), with local mode selected and quantization disabled. It excludes plusarg decoding and full-core integration. The final difference query covers the eligible family. Latch and reset warnings arise from unused library models. The slice itself is combinational.

Run the [offline check](verify.py) here with assertions enabled. Fresh mapping requires Python 3.12, YoWASP Yosys 0.72 and SOOM set to the original checkout at e680967754fc79d727e9919011e5cdcaee2cdb25. The script fetches pinned cells.lib and cells.lef in scratch if absent and compares regenerated tables and [digests](digests.txt).

```sh
python3 -B verify.py
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" "$SOOM"
```
