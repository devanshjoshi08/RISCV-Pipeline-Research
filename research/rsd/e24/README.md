# E24 · Independent prediction and program checks

[RTL table](Table.sv) · [Dual-lane RSD harness](patch.py) · [Audit](audit.py) · [Per-address evidence](sites.csv) · [Raw logs](records.tar.xz)

The first unit test [failed on state 39](first-test.log). Allocation had sampled the wrong replacement state. The corrected version passed [300,000 whole-table comparisons](test.txt) including concurrent service, aging, and 600,000 predictions. Use an empty output location with `bash e24/test.sh /absolute/scratch/table`. The C++ reference and SystemVerilog are independent implementations of the same policy.

The native RTL now supplies directions. Both lanes are checked against the software model before the service edge, including invalid and wrong-path lookups. The 66 runs comprise the 26 primary images and seven alternate B images once per arm. [All 44,386,048 lane comparisons](audit24.log) and all E23 aggregate fields matched. Every retired conditional PC and outcome, 4,086,916 across both arms and all runs, matched the Unicorn reference stream. Final integer registers, final PC, FP zeroes, outcome counts and training service invariants also passed. This tests the exercised programs and is separate from a complete ISA or pipeline proof.

In [programs.csv](programs.csv) and sites.csv, suffix counts any periodic low 22, while full and phase apply only to mode 31. Phase counts a nonzero encoded age distance (length 30–156). A zero field in these columns for mode 30 is by definition. Symbols come from the nearest text symbol at or below the PC. Changes at a site are paired across two complete trajectories. One may have taken a different speculative path before reaching it.
