# Does the split help, or just the new row assignment?

All 68 programs have already been exposed. No tuning or selection using these results. For each of the four cohorts report geometric mean cycle changes vs the same loop-assisted raw control, the existing Q (repeat) and one-bit extension (older). Record changes in errors and redirects. Keep the existing guarded exit-only override, logical storage, input stream and ports. Treat a consistent win against all three controls and an independently supportable cost margin as necessary before investing in a new held-out experiment. Inspect all controls irrespective of outcome.

Use the [same widths and equality flag](../window/PLAN.md). Initial enumeration suggests a top-row bit alone also separates the flag, for these widths and folds only. All arms compute an XOR modification from history at both lookup and training.

- **tag** injects equality only in tag[8]. This keeps the row logic unchanged and can decouple index timing from the new feature. It forces both children to compete at one slot.
- **row** injects equality only in row[7]. This saves the tag operation and assigns the children different slots.
- **two** puts equality in tag[8] and h[W] in row[7]. If both dimensions are independent, four children are distinguishable with only the row timing of a single history bit. It can increase conflicts and training fragmentation. This exploratory arm tests whether retaining the one-bit control information matters.
- **placebo** uses h[0] on both wires, with no additional history. At W=16 the native key loses orientation, so h[0] alone could separate complement pairs. Use h[0] XOR h[1] instead **at all three widths** to ensure a deterministic function of each original key. Verify exact preservation of the original partition at fixed PC. This is a remapping control, outside the three claims of added information.

Test four cold-run anchors on the new simulator first. This intervention varies no memory predictor. It cannot identify fixed-address causal effects independently of cross-address changes. Count all negatives. No change here supplies a new held-out sample.
