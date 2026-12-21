# Audit of the fixed control

The [paired results](fixed.csv) cover the three groups in the [follow-up plan](../threshold/PLAN.md). The [checker](fixed.py) reads 806 archived logs. For each program it checks a native anchor and four readouts under each of three loop policies. It checks the identifiers, rejects any FIFO loss, validates all per-site executions and taken counts against the functional reference, and checks retirement totals. It reuses the independent [supplementary reader](blind.py) for the retirement fields and paired estimates. It compares the recomputed results with all 186 fixed rows and all 27 published contrasts. Run here with Python 3 and assertions enabled.

```sh
set -eo pipefail
python3 -B fixed.py | cmp - fixed.csv
```

Each cell gives the geometric mean cycle change in percent and the summed change in direction errors, candidate minus matched reference. The suffix L enables full loop overrides. E enables exit-only overrides. No suffix means the ordinary predictor. Within each pair the same loop rule, table sizes and raw 64-bit history are used. The CSV also includes quantized controls, inverse fixed/literal ratios, the median and all single and double omission ranges. A period budget is a break-even calculation only.

| Comparison | Original 45 | Next nine | Final eight |
|---|---:|---:|---:|
| Fixed / raw | −0.00282%, −25 | −0.08235%, −123 | −0.06410%, −128 |
| Literal / fixed | −0.00517%, +189 | −0.08285%, −98 | +0.03843%, +40 |
| FixedL / both | −0.12425%, −1,837 | −0.07081%, −96 | −0.01977%, −83 |
| LiteralL / fixedL | −0.03191%, −141 | −0.12141%, −151 | +0.00190%, +31 |
| FixedE / exit | −0.01612%, −116 | −0.08763%, −134 | +0.00636%, −34 |
| LiteralE / fixedE | −0.01558%, +392 | −0.08908%, −102 | −0.02752%, −15 |

On the last eight the full-loop mean improves over raw even without measuring distance beyond the eligibility test. This refutes a requirement for distance to get that aggregate direction. The full-loop literal/fixed comparison there ranges from −0.02427% to +0.03046% under single omissions. The corresponding ranges on the first two groups are strictly negative. A claim of general superiority for either readout would exceed the evidence. All programs had been exposed before these comparisons.

At FastLZ PC 6492 full-loop fixed saves 76 errors over raw, three more than literal. At COBS PC 6284 fixed adds 14 errors versus raw and literal saves 92. At PC 6364 fixed saves 117 and literal saves 110. These counts come from site summaries in separate runs. Changes in errors at a site can be indirect and cannot be converted directly into cycles. Only the earlier [FastLZ mask experiment](../fastlz/README.md) tests the location of the literal intervention.

## What the remap can do

Let n be the first mismatch with the bit 12 positions newer, with n=64 if none. For n≥32 the literal high-byte mask is 0x60 XOR max(0,63−n). The fixed mask is 0x60. Both bypass below 32. Thus fixed and literal agree below 32 and at or beyond 63. On a common request, fixed cannot distinguish two histories having the same low 32 bits. It maps both 0 and 0x60000000 to 0x60000000. The XOR changes positions 30 and 29 and breaks the tested periodicity, so the fixed map is idempotent. It is a remap of a single bank input. The 64-bit bank retains the original history.

At a fixed packet address, remove the common address XOR. Let K be the linear 32-bit bank history contribution to the 8-bit row and 9-bit tag. For each j=0…31 the row XORs x[j] into bit j mod 8. The tag XORs d[j]=x[j] XOR x[(j+1) mod 32] into bit j mod 9. Fixed adds exactly (0x60,0x00a) whenever eligible. On a common stream this preserves pairwise row and tag equality within each eligibility class. It can change collisions across classes and hits on cold tags. The native table resets tags to zero and tests equality without a separate valid bit. Subsequent execution and training can diverge.

For an eligible word, tag bits 0 and 3 coincide before the address XOR. They sum the differences at 0, 9, 18, 27 and at 3, 12, 21, 30 respectively. Both lists cover residues 0, 3, 6, 9 modulo 12. Neither touches the wrap at 31. Fixed toggles tag bit 3 and leaves bit 0 unchanged, so the eligible tag sets before and after are disjoint at any one address. Each spans 64 tag values, 256 rows and 2,048 distinct pairs by enumeration.

## Eligible key sets

For arbitrary synthetic templates, the eligible native keys form a linear subspace E, since repeating a 12-bit template out to 32 bits and applying K are both linear. A byte b translates E by K(b shifted left by 24). Two translated sets are equal if the XOR of their offsets lies in E and disjoint otherwise. The checker enumerates all 4,096 templates and 256 byte differences. Exactly the following differences keep E unchanged, in hexadecimal.

```text
00 07 48 4f b2 b5 fa fd
```

The 32 literal masks (60…7f) give 16 distinct sets. Each mask shares its set with the mask differing by 07. For the nine quantized masks only 00 and 07 share a set. For instance K(0x61161161)=K(0x07000000), and the first word repeats template 0x161. Thus the eligible union has 32,768 keys for literal and 16,384 for quantized. Each template can be combined with each mask by choosing the higher history bits appropriately. These are attainable key sets for a fixed address in a synthetic model. They make no assertion about frequency, prediction quality or table capacity. The [spread analysis](SPREAD.md) examines separating these classes.
