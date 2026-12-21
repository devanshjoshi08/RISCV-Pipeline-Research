# Cost check for all periods through 12

On the eleven new programs, an exploratory extension from the six divisors of 12 to the entire family saves 0.539% geometric-mean cycles versus raw and 0.019% versus the three-way loop predictor. The latter comparison has five improvements, six regressions, **31,599 more total cycles** and 1,017 more direction errors. Versus the four-way loop predictor with P2 the extension uses 0.007% more cycles. Leaving out one program reverses these near ties. On the 26 development programs it takes 1.964% more cycles than the three-way raw loop control.

[Mapping script](measure.py) reuses the earlier identical 4,096-bit mapped table, 32 controller registers, Nangate45 library, area accounting and [zero-wire delay estimator](../../synthesis/whole.py). [Results](whole.csv) are at this smaller boundary only. The serial version applies the [verified exact transition](../run/union.svh) twice. The early version precomputes 0, 1, 00 and 01 and selects after directions become available. Both restore from saved histories. Two serial and four early controller cells initially exceeded drive limits. [The repair](repair.py) changed only those [gate sizes](upsized.csv), checked every connection and reran load checks. Zero excess loads remain at this boundary. The first analysis attempt lacked copied baseline map logs, which are now included as required inputs.

| Design | Controller area µm² | Total area µm² | Longest active path ps |
|---|---:|---:|---:|
| Raw | 678.8 | 51,835 | 2,144 |
| Split P12 | 1,119.3 | 52,276 | 2,149 |
| Family serial | 2,583.7 | 53,740 | 2,763 |
| Family precomputed | 2,548.5 | 53,705 | 2,720 |

The precomputed family still raises the longest modeled path by about 27%. These are two implementation points with no physical routing. A faster family implementation might exist. The earlier [physical study](../physical/README.md) uses a different, larger boundary and does not include this family. Do not attribute its packed area or timing to mode 41.
