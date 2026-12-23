# GPU reproduction and attempted falsification

Time 11:44 UTC. Use warm prefix lane 29 followed by disjoint test lanes 22–28 and 30 in the existing 32-lane numeric archive. Keep every emitted ID in device memory and copy it to the host inside the measured region, then retain only a hash. Use the original inference model and compiled kernels with a separate trial harness. No audio or decoding. Full-support integer CDF target, 32 additional rows, warm prefill excluded for every arm.

Run one ordinary target row and the shape-aligned two-row target with asynchronous dispatch on every step, after groups of four, or only at the end of the request. All six controls read back the time series once at the end. Require output equality between dispatch strategies of the same arithmetic. Permit a difference between widths only as a disclosed numerical limitation. Compare per-head verification and update, product verification and per-head update, and product verification with fresh deferred proposals. Run all nine in shuffled order within lane. Evaluate ordered per-lane speed ratios and compare with the strongest AR control. Record no rollout IDs. Verify arithmetic and cache validity separately.

After seeing a smaller same-law timing margin, repeat the same held-out lanes and generation seeds with a second randomized policy order. Keep all runs irrespective of the sign of the effect.

Additional numerical checks use independent exact-rational transitions on active CDFs and a private instrumented copy of the GPU resolver. Binary search the effective 23-bit gate thresholds using the device arithmetic, compare the actual draw with the ideal rational inequality, and distinguish rare potential differences from outcomes on a fixed tape. Run lanes 22, 24, 27, and 30. Check all active columns against a separate AR2 forward pass, including later rejected proposals. Keep this out of timings.

Additional stronger AR control after two orders. Compile four sequential AR2 steps into one fixed MLX graph, compare all 32 IDs per head under the same ticket deck and include ordinary AR2, tree, heads and fresh policies at the same shuffled positions. Warm prefix lane remains 29.
