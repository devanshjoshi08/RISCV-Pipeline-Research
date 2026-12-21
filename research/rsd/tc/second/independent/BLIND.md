# Supplemental readout audit

This audit follows the [confirmation plan](../blind/PLAN.md) on the [separately selected programs](../finalapps/SELECTION.md). It keeps the earlier nine applications, the 45 original applications and all COBS variations out of the estimates. The primary comparison is **literalL versus both**. Both configurations preserve the 64-bit history and its checkpoints, halve the bimodal table and use the full guarded loop rule. LiteralL changes the 32-bit bank read and training keys for periodic matches of length at least 32. The projected countdown is capped at length 63. The secondary quantized design changes that byte at eight thresholds beginning at 33 and ending at 61.

## Audit method

The [reader](blind.py) decodes all conditional targets from RV32 words and checks the functional reference rows and Unicorn totals. For each program it requires a separate native anchor plus four ordinary modes, six guarded loop modes, two readouts without loops and two readouts with loops. It checks headers, per-PC executions and taken counts, retirement and site error totals, and exact native versus raw logs after removing raw mode identifiers. No score table feeds these calculations.

* [Arms](blind_arms.csv) preserves zero and nonzero override counts for all modes. The digest covers the ordered records between the header and retirement summary, including any FIFO drop notices. The [loop instrumentation](../loop/patch.py) records a changed saved direction on an eligible training update. Corrected and introduced count outcomes relative to that packet's saved underlying vote. They cannot be subtracted from retired direction errors to infer another execution. An empty list is compatible with same-vote loop advice or advice absent from training. Identical override logs do not establish identical speculative activity.
* [Pairs](blind_pairs.csv) uses 100 times the geometric mean of candidate/reference cycle ratios minus 100. Negative changes mean fewer cycles. Each eligible application counts once. Min1 and max1 span single omissions, min2 and max2 all pairs of omissions. The period budget equals 100 times the reciprocal mean ratio minus 100. This is the hypothetical uniform clock-period change that would erase the mean cycle difference. It gives no timing estimate. The geometric mean excluding startup subtracts cycles before the first retirement. Error counts are totals.
* [Application influence](blind_influence.csv) reports the primary comparison, both vote counts, equality of ordered vote-change logs excluding FIFO notices, and leave-one-out cycle and error effects. [Sites](blind_sites.csv) contains per-PC direction errors under every non-anchor configuration. The site residual removes the largest absolute error movement algebraically. It does not apportion cycles. Aggregate cycle changes also depend on other redirects and overlaps.
* Guarded exit allows exit overrides only, both permits body and exit overrides, and J enables the joint history encoder. Base disables loop overrides at the reduced bimodal size. The full-size controls include raw, long, projection and joint, as well as both raw-backed readouts. Literal and literalL have no short-match marker. Projection retains it. Quantized and quantizedL instead flip bits at threshold crossings. The independent script reports additional head-to-head comparisons with the primary candidate to expose stronger alternatives.

From this directory with Python 3 and assertions enabled, run

```sh
set -eo pipefail
for k in arms pairs influence sites; do
    python3 -B blind.py "$k" | cmp - "blind_$k.csv"
done
```

## Observed results

All eight candidates qualified. Each configuration retired 4,897,756 instructions including 947,863 conditional branches at 450 distinct program and PC pairs. All 120 logs pass. The [cross-check](blind_compare.py) matches the separate scorer's 112 non-anchor result records, all 64 guarded count records and all 36 shared contrasts.

**The matched cycle effect is small and stronger controls exist.** LiteralL uses 0.01787% fewer cycles on geometric average than both. Four programs improve, three tie and sieve regresses. The median is −0.01240%. Removing startup gives −0.01804%. Omitting one program gives −0.03818% through −0.00618%. Omitting fastlz and rectpack together reverses the result to +0.00701%. A 0.01788% increase in clock period would erase the primary cycle advantage. The [isolated readout timings](../quantcost/summary.csv) do not establish such close clock matching in a complete core.

| Candidate / reference | Geometric cycle change | Fewer / equal / more cycles | Direction error change |
|---|---:|---:|---:|
| LiteralL / both | −0.01787% | 4 / 3 / 1 | −52 |
| QuantizedL / both | −0.02269% | 4 / 3 / 1 | −24 |
| BothJ / both | +0.11731% | 1 / 1 / 6 | +270 |
| LiteralL / exit | +0.09093% | 3 / 1 / 4 | +302 |
| LiteralL / raw | +0.04828% | 4 / 1 / 3 | +186 |
| Base / raw | +0.00764% | 0 / 7 / 1 | +20 |
| Both / raw | +0.06617% | 4 / 1 / 3 | +238 |
| Exit / raw | −0.04261% | 5 / 1 / 2 | −116 |
| Literal / raw | −0.02570% | 3 / 3 / 2 | −88 |
| Quantized / raw | −0.04085% | 4 / 3 / 1 | −78 |
| Joint / raw | +0.09432% | 1 / 1 / 6 | +205 |

LiteralL saves 336 errors at 51 sites and adds 284 at 53. The largest saving is 73 at fastlz PC 6492. Omitting fastlz leaves 15 additional errors while the geometric cycle difference still favors LiteralL by 0.00618%. No guarded run reports a FIFO drop. LiteralL records 245 changed votes (171 corrected, 74 introduced) and both records 256 (179 corrected, 77 introduced). Their override sequences agree exactly in the three tied applications. Of those, fix16 records no changed votes in either arm. Fannkuch and sqlend record 70 and 30 respectively in each arm. The five applications with cycle changes have different recorded override sequences. The matched comparison therefore includes feedback from changing the TAGE vote in a loop-equipped system.

## Retired-history diagnostic

The [optional replay](blind_context.py) validates each trace hash, branch target, execution count and outcome. It measures the period-12 suffix length of preceding retired conditional outcomes, without padding the initial history. It counts lengths at least 32, at least 33 and at least 63. It also counts visits grouped by retired PC and matching low 32 bits that see multiple capped ages or multiple quantization bins. The kernel columns use dynamic function boundaries matching the [application audit](../finalapps/qa.py). A name from an ELF symbol is left empty when no sized text symbol covers the PC.

There are 229,314 visits after length at least 32, of which 206,652 already reach the cap at 63. Only 113,834 of the qualifying visits are inside the named kernels. Fannkuch, sqlend, fix16 and optparse have no such visits within their named kernels. Whole-program observations include preparation, support and checking routines.

The primary contrast gives eight fewer direction errors across 320 kernel PCs and 44 fewer across 130 other PCs. At 368 PCs with no length-32 qualifying visits, 65 change error counts for a net saving of 73. At the other 82 PCs, 39 change for a net increase of 21. In particular, none of the 1,916 visits to fastlz1_compress at PC 6492 qualifies by this retired-history test, yet errors fall from 126 to 53. A local gain from more distinct periodic ages at that branch does not follow from this evidence. The retired suffix differs conceptually from the speculative and packet histories presented to TAGE. Shared entries, training and override interactions also affect predictions.

Run `python3 -B blind_compare.py` after the four checks above to repeat the joins against [stored contexts](blind_context.csv). To regenerate those contexts from a [rebuilt workspace](../finalapps/README.md) containing batch and work, run `python3 -B blind_context.py "$finalapps/batch" | cmp - blind_context.csv` with the same RISC-V binutils on PATH.
