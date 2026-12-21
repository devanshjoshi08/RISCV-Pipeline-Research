# Check the incumbent tag before training

[Plan](PLAN.md) · [RTL change](patch.py) · [Paired scores](summary.csv) · [Per-program events](events.csv) · [Independent checks](../review/README.md)

Suppress the tagged provider counter and usefulness updates on a current-tag mismatch. Continue unchanged base training, loop processing and allocation decisions at that request. The update-side tag access may require a read port, a duplicate array or scheduling changes, plus a comparator and gating. Equal stored state alone does not pay for this. Same-tag replacements and consecutive-write hazards remain possible.

Cycle changes in percent use equal program weight within each cohort. Negative values favor the first alternative.

| Comparison | 45 | Nine | Eight |
|---|---:|---:|---:|
| Guard / unguarded, raw | +0.00727 | −0.03018 | −0.07964 |
| Guard / unguarded, literal | +0.00991 | −0.00382 | +0.02577 |
| Literal / raw, unguarded | −0.03170 | −0.17663 | −0.02115 |
| Literal / raw, guarded | −0.02906 | −0.15031 | +0.08432 |

All six within-history medians are zero. For each control with zero mismatches the guard has zero skips and reproduces the original per-site and aggregate results. The reversal on eight motivated the [first-request test](../first/README.md). These are implementation-sensitivity measurements. There is no uniform benefit or established architectural violation.
