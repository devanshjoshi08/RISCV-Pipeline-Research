# E25 · Matched speculative loop comparator

[New front end](patch.py) · [Count rules](spec.hpp) · [Independent review and numeric checks](../audit/e25.md) · [Outcome grid](../discovery/results.txt)

The [independent loop learner](../compact/loop.md) tracks completion and confidence per PC. The E22 serviced count can lag several iterations, while an immediately updated correct-path table can see information still in flight. Measured timing and artificial delays [bound the difference](../loop-feedback/README.md). E25 updates one live count for each matching fetched conditional, preserves the separate serviced learner and restores live counts on a redirect or frontend clear. This approximate policy can lose older in-flight progress. The E25 repair follows the read and service. [E27](../e27/DESIGN.md) moves it before the read and fixes an invalidated second-lane update.

At fixed 30-bit checkpoints, the matched cl design uses 3,464 TAGE bits, 512 loop learner bits and 120 speculative count bits. It reduces the 256-bias-entry learner to 196, folding the last 60 indices down by 128. xl retains 256 entries and totals 4,216 bits as a sensitivity check. Comparisons involving different arrays include both capacity and aliasing effects. The cl and xl names in E22 and E23 are local to those earlier builds, where no live counts are used.

The [unseen program runs](loopsNew.csv) cost 0.015% more geometric-mean cycles with phase added to the matched loop design. That difference changes sign with earlier recovery. Standalone phase lost 0.48% to the matched loop design on the same inputs. Neither result supports replacing a good loop predictor.
