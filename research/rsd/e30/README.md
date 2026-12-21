# E30 · Cross-check on the second predictor

[Plan](DESIGN.md) · [Development](gehlDev.csv) · [Transfer](gehlNew.csv) · [Per-program comparisons](../discovery/programs.csv)

The guarded GEHL model reduced geometric-mean cycles by 0.771% with the new history word compared with a raw one, at 4,096 logical table bits per arm. The 26 programs include 15 wins, six ties and five regressions, with 2,976 fewer direction misses in total. The largest gain can be removed while retaining a 0.509% cycle reduction. On the eight transfer programs alone the reduction was 1.297%. The phase design used 0.632% more cycles than the fixed-run control and 0.647% more than the backward-count control on the full cohort. Both beat the encoded GEHL arm after removing any one program. This supports a gain over shifting raw history in two different predictor families. It does not support the strongest possible comparative claim.
