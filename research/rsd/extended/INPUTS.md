# Matched input pairs

Selected after validating the default inputs and before building the pairs.
Both members have the same repetitions and must have byte-identical .text.
Only the initialized data may differ. Each pair has a separate C driver calling
the BEEBS function(s), with expected values computed in Python. No tuning by
branch-prediction or cycle results. Choose repetitions by rounding 350,000 divided
by the larger single-iteration body count, with a minimum of one.

| Kernel | A | B | Expected value |
| --- | --- | --- | --- |
| dijkstra | Dense weighted graph | Sparse graph with directed ring | Floyd-Warshall, all pairs |
| levenshtein | Five related 12-character words | Five unrelated words of the same length | Sum of pairwise edit distances |
| fdct | Constant 8×8 tile | 8×8 tile varying at horizontal cosine mode 4 | Known DC and AC coefficients, rest zero |
| aha-compress | Sparse masks | Dense masks on the same words | Packed bits for four routines |
| strstr | Repeated near-matches | Repeated exact matches | Count matches after position 0 plus terminal miss |
| tarai | (9,5,3) | (10,6,4) | Takeuchi closed form |
| cnt | Grouped signs | Deterministically shuffled signs | Sum of nonnegative elements |

The FDCT pair serves as a negative control for data-dependent control flow.
Identical data-independent work is expected. Count each pair as one program,
as in the duration test. The upstream verifiers apply only to the standard and
long batches. Preserve every fault test and unsuccessful attempt.
