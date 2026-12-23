# Inferring operand roles from incomplete traces

New implementation on 2026-12-23. The memory lane has a C++ solver for the address/data roles of integer stores. Attempt independent verification with a Python record parser, versioning and pairwise projection. Use only the restricted ordinary two-source case at first. All dynamic records may contribute equations. Count stores in [600k, 1800k) by measured occurrences. Pilot covers first two named windows plus sqlite, one low-coverage case (cppcheck) and one high-coverage case (zstd). This is an offline attribution study. No label accuracy on real traces is known. Reproduction is separate from testing assumptions.

If labels permit, extend to learning the address multiplier at each single-register site by enforcing consistency across all repeated accesses. Controls should not hardwire a source order. Versions, displacement stability, operand completeness, identical code, non-changing segment bases, properly captured payloads and ordinary scalar store semantics are assumptions. Width-inferred zero extension, extra operands and conditional stores warrant separate checks. Test a second application on x86 v1 with missing register overlaps and no values. Observe only operations with stable resource descriptions and address or branch-label changes. Seek necessary alias clauses from changed observable sinks reached by equivalent hidden computations. See [closest work](../literature/trace_consistency.md).

## First replication

Independent Python implementation on 26 SPEC26 1.8M instruction prefixes, including 600k warmup each. All 312 aggregate checks against the two basic C++ arms matched. Of 1,135,368 measured dynamic observations in this scope, a last-slot address is excluded for 153,471 with local witnesses and 441,918 including projected constraints. Unique masks rise from 9,768 to 294,040. These are **conditional deductions**. A byte-swapped MOVBE generated test in [xedge2](../memory/data/xedge2.csv) excluded the correct role in 512 cases under the default model. Do not generalize from agreement between solvers. Test both payload orders in stronger variants.

```sh
python3 -B cert/roles.py
python3 -B cert/roles.py --select 710 714 721 723 729 734 735 750 753 --depth 0 1 --tag other
python3 -B cert/roles.py --select all --stage phase2 --tag roles_transfer
```

## Wider arithmetic and fixed coefficients

A separate [Python implementation](project.py) uses up to 32 address and payload bits, considering 32-bit addressing wrap, direct and swapped data order fixed per store, and unique single-register input deltas. Clip at three distinct deltas per operand pair before intersecting. Propagate possible coefficients for one-register witnesses across at most the first 48 distinct useful pairs per store. This only drops constraints. It is an incomplete local filter, not a proof that a surviving assignment exists. The first unbounded run reprocessed millions of repeated stack witnesses and was interrupted before producing results.

[Five-window check](wide.csv). Out of 220,727 dynamic observations, nine omitted, last-as-address exclusion rises from 100,194 to 102,902 under direct order, but falls to 87,696 after restoring both payload orders. Unique masks 74,453 → 77,161 → 67,072. No further constraint removal in this bounded consistency screen. The model change dominates the width gain. Do not escalate this solver without independent ground truth.

```sh
python3 -B cert/project.py --select 706 777 708 707 727
```
