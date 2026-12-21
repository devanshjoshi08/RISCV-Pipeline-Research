# Last-input speculation through a mask

**Stop at the screen.** Across 50,937,474 retired instructions, only 225 substitutions had a wrong full input, correct result and a wrong prior consumer result. That is 0.00442 per thousand instructions under perfect selection. Aha-compress contributed 167 and was the only program above 0.25 per thousand. Removing it leaves 58 in 50,581,817 instructions, or 0.00115 per thousand against the [prespecified](PLAN.md) 0.10 threshold. The breadth requirement was six programs spanning at least two cohorts.

| Stage | Count |
|---|---:|
| Retiring register AND, OR and shift consumers with rd ≠ x0 | 912,820 |
| Exactly one source still pending at rename | 129,832 |
| Pending source is an allowed arithmetic writer | 99,680 |
| At least two ticks of nominal readiness lead | 93,794 |
| Output depends on late source | 90,460 |
| Prior instance retired strictly before rename | 90,335 |
| Predicted full input equals actual input | 24,684 |
| Last consumer result equals current result | 18,681 |
| Recomputed result equals current result | 27,045 |
| Recomputed result correct despite a wrong full input | 2,361 |
| Also missed by the prior-result control | 225 |

The three prediction comparisons use the same 90,335 opportunities. The rows for their individual hits overlap. A policy trying every prediction would produce 63,290 incorrect results. In just two cases different low-five shift counts still gave an exact logical right-shift result. Neither surpassed the prior-result control. All 225 unique results were certified by the consumed bits, with 202 ANDs, two ORs and 21 arithmetic right shifts of late data. See [operand roles](roles.csv), [programs](programs.csv) and [cohort totals](summary.csv).

## Branch relevance

Of 131,917 retiring mistakes resolving at least eight ticks after rename, 2,524 directly use an eligible writer. **None** directly uses a unique hit. Across all branches, unique hits feed 25 retiring comparisons including 13 mistakes. Only two comparisons, one a mistake, meet the secondary timing test. Direct uses count each dynamic branch at most once. They can consume a result already available by branch rename, so mere use need not imply a timing opportunity. The test omits longer downstream chains.

## Interpretation

[Selection and controls](../NEXT.md) use the most recently retired instance of this consumer PC. The source control requires equality of its complete 32-bit input for the same operand position. The direct-result control uses that instance's destination value. The masked control recomputes with the other current input. A full guessed value with validation only at this consumer would provide the same exact results. This screening compares validation rules and history reuse. No reduction in predictor storage follows.

The ready source must have written back before rename or be x0. No required live-in was unknown. Late writers include OP (including M), OP-IMM, LUI and AUIPC. For a native bus time W and rename R the lookup at R+1 must precede W−1 by at least two ticks. The timing-only prediction assumes available operands and ignores competition, validation and recovery. Histories are unbounded per PC, updated only on retirement. This optimistic selection bound applies to this specific predictor and timing convention. A different producer-based or context predictor could behave differently. The traces measure no alternative execution, IPC or net benefit.

## Reproduction

Run `python3 -B check.py` here. It checks every eligible event, recalculating both true and predicted outputs with Python arithmetic and reconstructing bit masks independently. It checks program and branch denominators against [the earlier RV study](../rv/programs.csv), regenerates all three CSVs in memory and evaluates both thresholds. The archived [records](evidence.json.xz) contain each program's cohort, filter and direct-use counts, plus a hex stream of 14 little-endian words per eligible event. In order these are the ordinal, PC, operation, late role, WB minus rename, late value, ready value, result, history-valid flag, prior input, prior result, recomputed result, mask and eligibility class. Class 2 means unique. Classes and operations are defined in [scan.cc](scan.cc). The aggregate branch links, eligibility and strict history timing need the original paired traces to recompute.

For full replay, the collector verifies trace and timing SHA-256s against the same manifests and [timing archive](../rv/evidence.json.xz), compiles one C++17 scanner in external scratch, and checks equality with the archived event stream. No simulator rebuild is needed. Use the earlier local directories or their regenerated equivalents.

```sh
z=/tmp/epoch-tc.nsR7uhRo
cross=/tmp/tc-cross.yYVNyBxk
python3 -B collect.py "$cross/bypass" "$z/batch" "$z/newapps/batch" "$z/finalapps/batch" "$cross/apps/batch"
python3 -B check.py
```
