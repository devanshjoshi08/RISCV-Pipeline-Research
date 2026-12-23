# Payload launch opportunities

Run `python3 -B store_pointer.py > candidate.csv` and `python3 -B store_pointer_score.py candidate.csv`. The second test generates a separate program with `python3 -B payload_field.py > candidate2.csv`. The field score reads the frozen `payload_field.csv`. Frozen sources derive from the original graph and prefix manifests in `store_pointer_protocol.sha256` and `payload_field_protocol.sha256`.

The pointer-field oracle considers any line from one before the value's line to four after, perfect recognition of the useful line, and no resource costs. Lead must cover the simulated service latency before nominal use. Replacing those latencies with L1 service in a fixed-opportunity replay gives the following schedule diagnostics in cycles. Totals aggregate samples regardless of workload weight. The denominator counts 21.6M AArch64 and 16.8M x86 measured macros.

| Window set | Baseline | Store fields | Store only, after load fields and last stride | Load fields | Load direct only | Load fields beyond address oracle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CBP AArch64 | 9,917,121 | 439,229 | 223 | 527,263 | 88,897 | 23,841 |
| SPEC26 | 8,445,345 | 968,249 | 9,263 | 1,235,558 | 77,743 | 76,941 |

In the final column, replay the union of load fields and an address oracle, then subtract the benefit of the address oracle alone. The address oracle has timely visibility of a preceding neighbor within four lines, plus an optimistic prior stride at the same load PC extrapolated up to eight iterations without timing constraints. Removing every such neighbor regardless of timing leaves 2,859 and 44,463 cycles respectively for load-only replay. The latter includes 36,056 from direct line matches, weakening the case for additional field offsets.

AArch64 values derive from recorded GPR writes, excluding untracked initial values; no attempt to resolve mixed byte order or malformed records. A nominal 2048-instruction age bound and the observed order of a demand or write to the target line limit eligibility. There is no actual prefetch traffic or queue competition. The address oracle is overpowered for deployable hardware. Conditional residual opportunities are small, so freeze both directions before predictor development.
