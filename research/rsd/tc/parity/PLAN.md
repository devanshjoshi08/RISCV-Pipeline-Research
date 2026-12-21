# Targeted readout repair

The controlled learner [collision](../diagnostic/collision.csv) at n=156 is avoidable even with the original tag width. All following tests use already exposed data. Keep every arm and outcome regardless of sign.

Try exactly one XOR correction. On the longest table only, XOR parity of history positions 22…28 into fold coordinate 7. The 14-bit folded images of deviations at positions 22…28 are now e8+e7 through e13+e7 and e0+e7. These are independent and their span consists entirely of even-weight vectors with coordinate 1 clear. A deviation at any one position 0…21 maps outside this span. Any older marker deviation that includes position 29 and at most one of 22…28 also maps outside. P12 at offsets 10 or 11 can introduce an additional marker. Those two-bit deviations include coordinate 1 too.

Test the fixed-PC constant episode through every n=30…157 and same-phase comparisons for all template rotations. Re-run the full controlled sweep. Use exactly the same hash for raw, both encoded histories, marker, shared loop and split control. Evaluate immediate traces on all 26 development RV32, all 11 new RV32 and the 57 additional x86 windows. No timing claim. This is a failed general fix if its effects collapse on diverse inputs or it only repairs one diagnostic. Never swap it into the frozen primary.
