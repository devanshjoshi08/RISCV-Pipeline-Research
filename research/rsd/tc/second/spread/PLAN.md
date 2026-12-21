# Use all 17 key bits on the periodic family

A new experiment motivated by the [fixed-mask control](../threshold/PLAN.md). At a fixed address, the literal readout leaves a two-dimensional kernel. The first dimension complements the periodic template. The second involves changing the low age mask by 7. The native adjacent-difference tags have constant parity. Restore the missing two dimensions without changing history, checkpointing or predictor storage.

* Spread moves the distance bit at 26 to 31, retaining every other mask bit. In the eligible family this repairs the age collision. It preserves complement equivalence.
* Complete adds one final tag XOR on bit 0 in the 32-bit bank on both ports. The extra term is the newest history bit AND the period-12 test on the low 32 raw bits. This should also separate complements.
* Both use the same 63 cap and raw saved history as literal. Test exact separation for every one of 4,096 period-12 templates and 32 capped ages at one PC. Test aliases against the unmodified nonperiodic domain too. A bijection on the selected family alone gives no direction guarantee.

Use ordinary, full-loop and exit-only on all original 45, next nine, and last eight. Compare spread and complete to literal, fixed remap and raw under the same backend, and complete versus spread. Main test is complete versus literal under full override. Use existing controls and report all 372 new runs and sensitivities. All inputs have already been exposed. No parameter searches against observed results. Cost in a static mapped read, recovery and training slice. Confirm the derivation independently and check literature. Require a genuine gain over remapping and active alternative predictors before performance claims.
