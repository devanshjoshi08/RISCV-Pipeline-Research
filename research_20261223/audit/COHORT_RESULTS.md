# Sparse witness audit

Run `sh run_cohort.sh` followed by `python3 -B cohort_score.py`. Hashes in cohort_protocol.sha256 and cohort_results.sha256. Eight archived panels from two models, binary/beam trees and earlier/later draft points. Sixteen requests per panel. All variants matched exact full reference consumption including 102 predicted nonfirst child selections and 66 terminal bonus nodes across 384 deterministic decisions. These are repeated panels over eight prompts.

The target verifier draws one target winner per node from argmax, common Gumbel-max, or common Gumbel-max restricted to the 50 highest target logits. A proposal child remains possible if its upper score can reach every lower score offered as a witness. For top50, a witness must also rank ahead by unperturbed target score or there must be at least 50 known tokens above the child. Each compared SDOT uses a conservative ±2γ norm-product envelope against the reference. This does not cover rejection-ratio or residual-distribution samplers. Every reference trajectory contains the bonus at the final leaf or first mismatch, following any exact nonfirst child. First-only replay charges the whole predicted path and restarts at each newly required nonfirst child.

| Prepass | Projected rows | Active sparse dots including lookup |
| --- | ---: | ---: |
| Actual consumed | 875 | N/A |
| First child replay | 2,811 | 0 (486 passes) |
| Siblings | 2,472 | 4,263 |
| Own tree IDs | 1,555 | 22,103 |
| Plus visible context | 1,329 | 28,554 |
| Plus matched unrelated cohort | 1,314 | 65,516 |
| Plus static 64 opposite-fold target IDs | 1,254 | 72,779 |
| Plus nearest support 8 target IDs | 1,288 | 111,415 |

Each of the last three rows independently adds one signal to tree and visible context. The strongest static calibration reduces projected rows by 5.64% from that control, with no reduction in maximum rows. The reduction is only 11/414 rows on greedy and zero on the two early Qwen panels. A hidden nearest-neighbor probe is less effective and consumes more dots. No timing advantage is inferred, since active-only traversal can serialize sparse work and wide projection efficiency is nonlinear in row count. This control is frozen pending evidence that remaining row savings have architectural impact.
