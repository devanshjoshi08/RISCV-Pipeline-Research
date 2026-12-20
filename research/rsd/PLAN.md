# Out-of-order branch prediction research

Opened 2026-12-20 on research/ooo-branch-memory. The objective is a reproducible reduction in execution time on out-of-order RISC-V through branch prediction. IEEE Transactions on Computers is the intended venue. Work here is pre-publication research. Keep the manuscript on hold through independent replication of a novel result. The original repository and untracked evidence remain in their initial worktree.

## Decisions recorded before new simulations

- R0. Rebuild the pinned RSD revision using the archived pilot in preliminary. Require exact agreement in the six CSVs covering recurrence, update sensitivity and memory controls, and independent ISA and register checks. Resolve mismatches before extending the results.
- E1. Test whether training memory dependence index 455 earlier causes the 24-pass sort ranking reversal. Leave every other index adaptive. Cross six and ten active gshare bits with native, suppress-only-455, and identical forced training at calls 8 and 12. Also exchange early and late schedules. Trigger at retirement of the call, allowing for commit width. Record attempted, suppressed and applied training, guard write conflicts, require identical outputs and retired work. Expect six to regain an advantage with matched timing if the asymmetry is causal. Call boundaries are approximate interventions. No assumption that all signals originated on correct paths.
- E2. Screen independent non-cryptographic embedded workloads under the same histories and adaptive versus fixed-empty memory prediction. Include all attempted programs, correctness failures and null results. Three pilot kernels and all E2 inputs are exploratory. Reserve new workloads and inputs for later tests.
- E3. Stress the persistent-bit assumption with a finite lifetime for restrictions. Compare against a PC-only baseline and a compact multi-history direction predictor using the same nominal counter-table bit budget. Model latency, ports, metadata and training rules separately before calling a design competitive. Keep any simulation-only advantage explicit.

## Decision rule

A general mechanism requires effects on independent programs, inputs and a second processor or memory predictor. If a crossover is confined to one deterministic sort and permanent state, stop optimizing it. Trace the cause before proposing hardware. Check whether misses, elapsed cycles and load scheduling change together. Distinguish address aliasing, training on squashed paths, normal issue timing and changes in other resources. Use total cycles for identical binaries, keep startup separate where possible and report every slowdown. No perfect or disabled predictor is a deployable comparator. Disclose Codex assistance and preserve the human review trail.

## Evidence organization

The dashboard records decisions. The preliminary folder is an archived copy of the 19 December experiment. Reproduction logs, experiments, independent audit, literature and workloads have separate directories. Use scratch builds outside the repository. Never overwrite the archive, push changes or start manuscript drafting during exploration.
