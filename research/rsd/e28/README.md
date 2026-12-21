# E28 · Alternative regions and capacity

[Study plan](DESIGN.md) · [Independent counts and proof](../audit/e28.md) · [Results](summary.csv) · [Rejected first compile](rejected/README.md)

The 64, 128 and 256 row configurations have 4,096, 8,128 and 16,192 direction bits. Per row across the four banks, tags use 27 bits and four valid, counter and utility triples use 20. Eight two-bit bias entries per row add 16. Preference, replacement and age use 64 fixed bits. Each model keeps the same 30-bit external history. For the loop configuration subtract 256 bias entries and add the same 512-bit immediate loop control. Excess bias indices fold into lower slots. Larger designs also change the index hash, aging and aliasing.

Earlier and later regions of 18 programs are related observations. At 4,096 bits the first regions saw 1,365 fewer misses and the last saw 781 more (immediate feedback). The net 584 reduction in 90 million measured instructions reverses if cam4 is removed. In the larger configurations the last regions saw 580 and 647 fewer misses. The outcome does not establish robust improvement on general desktop or server workloads. Correct-path branch counts cannot determine execution time.

Use [the first regions](../champ/SELECTION.md) and the 18 [extra inputs](sources.csv) per [reproduction instructions](../discovery/README.md). The first larger-table generator overshifted a 32-bit intermediate. The archived corrected grid reruns all sizes with a 64-bit shift and warnings treated as errors. The 552 small-model anchors and all aggregate contrasts matched the independent checker.
