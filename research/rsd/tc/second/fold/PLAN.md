# Cost-driven projection screen

Motivation after seeing the [primary transfer](../PLAN.md). Long and joint recover many exits from two plain long loops. Preliminary mapped joint delay exceeds raw and even projection costs appreciable extra logic. Can we obtain useful separation in mixed histories by changing just the 32-bit bank wires? Explicitly give up the two long exits as a structural objective. Histories with identical newest 64 outcomes cannot receive different keys by this method.

Freeze all three [maps](columns.json) before any measurements on those arms. All modify only bits 31..24 of the 32-bit bank for index and tag, with the raw 64-bit update, checkpoints and all other banks unchanged. Bit zero is newest. Output byte = XOR of column j for each set history bit j from 24 to 63.

* Stride selects bits 24,29,...,59. It is nearly free wiring.
* Code seeks distinct indices for a constrained 69-member family with any fixed low 24 bits and address. Continue older bits with x[j]=x[j−12] from j=24. Include this nominal word, its forty isolated bit flips in the tail and its forty single recurrence breaks, which flip bits j,j+12,... through 63. The last twelve breaks duplicate isolated flips. The [generator](design.py) uses only the problem constraints and a fixed seed. The truth table establishes the property independently of how the columns were found.
* Shuffled permutes the same columns, preserving fan-in and all isolated-flip discrimination. Compare to separate a phase-specific effect from generic history mixing.
* Identity replays all 45 controls in the same build and logs native training tuples. Require byte-identical counters and sites to the prior independent native build.

Compare all 45 and their historical subgroups on identical inputs. Code versus raw and code versus shuffled are the primary comparisons. Keep stride even if it outperforms both. Report sign, dispersion, influence, counter changes, hardware cost and actual coverage of ambiguous classes on the native stream. Seek contrary evidence including additional collisions and displacement. This is an exploratory engineering test on exposed programs. Do not promote an index theorem into a speed claim.
