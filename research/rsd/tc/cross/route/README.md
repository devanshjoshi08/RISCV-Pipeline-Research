# Move the extra information off the row or off the tag

[Predeclared ablation](PLAN.md) · [RTL changes](patch.py) · [Paired changes](summary.csv) · [Independent reconstruction](../robust/README.md) · [Key proof](../inverse/README.md) · [Tag-only layouts](../wires/README.md)

**None of the four variations passed the joint comparison on all four cohorts.** The 68 applications were already exposed. All variants use the same exit-only loop backend, including its smaller base and 28 unused bits. Each of the 272 runs passed architectural trace, per-site and aggregate checks. Four additional anchors on codes 0, 1 and 2 reproduced the earlier logs exactly.

| Fixed-cycle change vs exit-only raw, % | Earlier 45 | Earlier nine | Earlier eight | Longer six |
|---|---:|---:|---:|---:|
| Both wires, equality (prior Q) | +0.05272 | −0.13107 | −0.04201 | −0.04735 |
| Tag only | +0.12970 | −0.13764 | +0.09094 | +0.02872 |
| Row only | +0.06539 | −0.12941 | −0.04027 | −0.03066 |
| Tag equality, row older bit | +0.14312 | +0.11373 | +0.33001 | +0.00379 |
| Placebo | +0.04752 | −0.13918 | +0.05213 | +0.06824 |

Tag-only keeps the address function unchanged. It confines the new dependency to requested tags while making both children compete for a single row. It loses against the unmodified exit rule on all six longer applications, adding 234 errors. Its one aggregate win against exit, older and repeat on the nine is smaller than that of the placebo. Row-only improves over exit on three groups but loses against Q on all four. The two-flag rule loses against exit on all four.

The [independent algebra](../inverse/README.md) confirms recoverability of both flags. Only three pairs occur per native key at W=4 and 8 since equality fixes the next older bit. At W=16, ambiguity between complements allows all four. The resulting support spans every 17-bit key at each PC, removing any cross-address exclusion based on key support. This mathematical fact does not assume a uniform reference distribution.

The placebo injects h[0] XOR h[1] into both wires. It is constant on each native key's preimage at a fixed PC. It can change full-key collisions **between** PCs, and the 16-bit bank can change even within-PC row sharing. Thus a win over one particular hash alone does not establish the value of a new history feature. See [paired omission tests](../robust/joint.csv) and [sharing measurements](../collision/README.md).

The static tag-only variant has [routed timing](../wires/README.md). The other three controls are simulation experiments only. No cost for a runtime multiplexer among these variants is assumed.
