# Independent route audit

The [plan](PLAN.md) fixes a joint comparison against exit-only raw, older-bit and adjacent-window repeat. It also tests placebo as an additional hurdle. All inputs are exposed.

**No route wins against all three controls across the four cohorts.** In the original 45, none of the three information-adding routes can beat all controls even after removing any one or two programs. The best common two-program omission for tag still leaves it 0.09258% slower than exit.

The first four numeric columns are signed geometric cycle changes in percent. Lower is better. The last three columns count individual applications and common omission sets where the route beats exit, older and repeat simultaneously. The placebo comparison is shown separately.

| Cohort | Route | vs exit | vs older | vs repeat | vs placebo | Apps | Omit one | Omit two |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| old45 | tag | +0.12970 | +0.10061 | +0.07694 | +0.08213 | 4/45 | 0/45 | 0/990 |
| old45 | row | +0.06539 | +0.03632 | +0.01266 | +0.01786 | 1/45 | 0/45 | 0/990 |
| old45 | two | +0.14312 | +0.11403 | +0.09035 | +0.09555 | 7/45 | 0/45 | 0/990 |
| old45 | placebo | +0.04752 | +0.01846 | -0.00519 | — | 9/45 | 0/45 | 1/990 |
| new9 | tag | -0.13764 | -0.10570 | -0.00658 | +0.00154 | 1/9 | 8/9 | 27/36 |
| new9 | row | -0.12941 | -0.09746 | +0.00166 | +0.00978 | 0/9 | 1/9 | 8/36 |
| new9 | two | +0.11373 | +0.14576 | +0.24512 | +0.25326 | 2/9 | 0/9 | 1/36 |
| new9 | placebo | -0.13918 | -0.10723 | -0.00812 | — | 2/9 | 7/9 | 21/36 |
| eight | tag | +0.09094 | -0.19251 | +0.13301 | +0.03880 | 2/8 | 0/8 | 1/28 |
| eight | row | -0.04027 | -0.32336 | +0.00174 | -0.09235 | 0/8 | 2/8 | 10/28 |
| eight | two | +0.33001 | +0.04588 | +0.37218 | +0.27774 | 2/8 | 0/8 | 0/28 |
| eight | placebo | +0.05213 | -0.23122 | +0.09418 | — | 2/8 | 1/8 | 4/28 |
| long | tag | +0.02872 | +0.05238 | +0.07610 | -0.03949 | 0/6 | 0/6 | 0/15 |
| long | row | -0.03066 | -0.00702 | +0.01669 | -0.09883 | 1/6 | 1/6 | 4/15 |
| long | two | +0.00379 | +0.02744 | +0.05116 | -0.06440 | 2/6 | 1/6 | 4/15 |
| long | placebo | +0.06824 | +0.09190 | +0.11564 | — | 2/6 | 0/6 | 1/15 |

On the nine, tag edges out repeat by 0.00658%. Excluding utf8 reverses that comparison. Placebo also beats all three controls. Only inih individually favors tag over all three, and placebo is 98 cycles faster there. Weighting matters. Tag takes six more summed cycles than repeat despite its lower geometric mean. Against placebo, tag saves 182 summed cycles and 57 errors while losing the geometric mean by 0.00154%.

On the eight, row beats exit but trails repeat by 0.00174%. Redirect counts can be misleading. In sqlend alone, row has 1,322 fewer redirects than exit despite 26 more retired direction errors and 509 more cycles. The [monitor](../../second/core/monitor.svh) samples redirects independently of the retired conditional stream.

On the six longer programs, tag trails exit on all six. Row reduces elapsed cycles versus exit but trails repeat by 0.01669%. None of the three routes adding information beats all four references on any whole cohort. No comparison changes sign when the measured prefix before first retirement is removed.

## What each test measures

[programs.csv](programs.csv) lists signed cycle and retired direction-error changes against each named reference, one row per simulation. Placebo compared with itself is zero by definition. [paired.csv](paired.csv) gives program-weighted cycle ratios as geometric percentage changes. Negative values favor the named route. The `cycles`, `errors`, `redirects`, `memory`, `ordering` and `branch` columns are summed absolute count changes. `saved` and `added` decompose errors by program and site. `no_startup_pct` measures the inclusive interval from first retirement through completion. Changing that endpoint cannot remove later cold-state effects.

[joint.csv](joint.csv) compares each route with all references on the **same** retained programs. If the retained cycle-count products for a route and the fastest reference are A and B, the worst comparison for n programs is 100((A/B)^(1/n)−1) percent. We compare integer products directly for wins and ties. The fastest reference can change with the omitted set. It is a single reference evaluated over that set, never a per-program oracle. Columns `best_pct` and `worst_pct` bracket this worst comparison across omissions. `individual` counts programs beating every reference in that row's reference set before any omission. The omission sets overlap heavily. Their win counts measure sensitivity and give no independent replication or significance test.

## Why the placebo can move performance

The checker enumerates all 65,808 short words across W=4, 8, 16 with the address contribution removed. At each width it verifies that all histories sharing a full native key also share the same placebo key and that distinct native keys remain distinct. For any fixed address the four images from independently toggling row bit 7 and tag bit 8 are disjoint. An extra distinction matters for `two`. With W=4 or 8 a fixed native key determines the entire newest word. Equal windows therefore fix the first bit of the preceding word. Only **three** feature pairs can occur per native key. At W=16 the complement ambiguity allows all four pairs. This gives 48, 768 and 131,072 distinct keys respectively over arbitrary histories.

At W=4 and 8, among halfword fetch addresses with bit zero clear, the native tag's bit zero equals h[0] XOR h[1]. The placebo simply XORs that retained bit into two other bits. Even across those addresses it preserves full-key equality, while row competition can change. The checker makes no blanket alignment assumption about speculative traffic.

At W=16 even an aligned address pair can split or merge. With hexadecimal halfword addresses and histories, (800,0000) and (80a,040e) both yield native (row 08, tag 000). Placebo moves the latter to (88,100). Conversely (808,058d) moves from (88,100) to (08,000). Even at one address histories 0000 and 0101 share the native row but separate after remapping. Histories 0000 and 0181 do the reverse. These are algebraic possibilities, with no measured frequency assigned.

Thus a placebo change can occur with no additional fixed-address information. The contrasts mix effects of individual conflicts, provider selection, allocation, timing of updates and the execution paths they induce. Neither matching storage nor a difference in simulated cycles establishes a hardware speedup.

## Reproduction

Run `python3 -B tc/cross/robust/check.py` from the repository root. Use `--write` to regenerate the three local CSVs. The checker reads archived logs without importing earlier parsers or running the simulator. It compares four cold anchors byte-for-byte with prior window logs, checks mode headers, completion, retired counts, conditional counts, taken counts by PC, override records and aggregate consistency. It independently computes paired and joint tests before checking the shared metrics against the route tables. The archives summarize retired execution. They cannot reconstruct every speculative prediction or prove the cost of a new logic path.
