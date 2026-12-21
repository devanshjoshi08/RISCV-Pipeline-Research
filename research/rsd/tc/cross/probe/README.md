# Which allocation was read and which one got training?

[Protocol](../PLAN.md) · [Signal capture](observer.svh) · [Independent key functions](read.cc) · [Totals](summary.csv) · [First mismatch](first.csv) · [Independent audit](../review/README.md)

The 124 runs pair raw and the literal 32-bit readout, both with exit-only loop support. Across 12,184,389 requests that reached training, 7,742,860 selected a tagged bank. **234 mismatches** comprise 213 intervening replacements with the same requested key and 21 changed keys without replacement. A further 190 replacements retained a matching tag. The latter include no proof of distinct owners. A matching tag alone is insufficient to establish identity.

| History | Requests including base | Tag mismatches | Replacement only | Key change only |
|---|---:|---:|---:|---:|
| Raw | 6,092,195 | 118 | 107 | 11 |
| Literal | 6,092,194 | 116 | 106 | 10 |

The monitor retains a pre-edge allocation record through the prediction file. It checks the correspondence to the saved packet, vote and training history. An allocation owner can differ from the most recent counter writer. A different owner can provide constructive sharing. Training ends at the original cutoff and trails retired conditionals by one in 35 of these runs. The [timing audit](../audit/README.md) documents the write delay, read semantics and consecutive-write hazard.

## Reading the capture

- [Categories](categories.csv) distinguish base, reset without prior allocation (implicit), another packet block or offset at another PC, another offset from the same start, same branch with another start (other_start), and identical or different low-W words at the same start and offset. Equality of these words need not imply equality of all inputs to Literal.
- [Counts](counts.csv) report each program, bank and category. The former vote and alternative can be compared on matching regular requests. The delivered direction can include a loop override. Vote errors concern requests at service, distinct from committed errors. A disagreement cannot measure alternate-path cycles. [Port counts](ports.csv) include consecutive writes, which sometimes have identical effects.
- `late` records a different tag at the requested row when the delayed training request arrives. `altered` compares the requested key with the lookup key. `replaced` follows the original row, and `same_tag` requires an unchanged requested key and matching tag after replacement. The reset tag can match before allocation. No invalidation is inferred.

## Capture correction

The initial diagnostic for a read concurrent with a delayed write did not account for holding a saturated counter. The corrected passive probe includes a discrepancy count for each bank. All 124 programs and modes were rerun. Every count was zero. The [saved digests](digests.csv) verify both captures by removing the five D lines to reconstruct the earlier version. Only one copy of the payload is needed. Early smoke runs are excluded.

Each file under `logs` is a lossless [transposition and XZ compression](pack.py) of complete stdout with a SHA-256 digest. [The scorer](score.py) checks both versions, recomputes keys, and compares remaining records against the original uninstrumented controls. No intervention occurs in this experiment. See [reproduction](../REPRODUCE.md).
