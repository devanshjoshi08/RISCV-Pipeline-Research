# 777.zstd_r.sp1 independent ranking challenge

The parent result is valid as a bounded statement about one fixed projected schedule. It does not establish a consistent ordering of two MDP policies under credible changes to queue capacity, miss threshold or wait cost.

## Design

Use 1.8M records including 600k warm. The input SHA and ZSTD_PROTOCOL.md are checked in zstd_gate.py. Shared dependencies are the pinned graph generation (memory timing edges, branch direction outcomes, and register producer IDs) and the conservative allowed role sets from the memory lane. zstd_gate.cc independently rebuilds byte producers, store ranks, a six-wide 384-entry scheduler and delayed path and writer predictors. Every unbounded-schedule rename, completion and retirement timestamp is checked exactly against Graph. The distance predictor recomputes polynomial histories from the original suffix rather than using the rolling update. Mask scores are optimized by exhaustive enumeration in connected components of interacting static PCs. The original configuration has 26 relevant ambiguous PCs across 25 components, size at most two. The code scores every admissible combination within each component, then sums extrema. This is exact conditional on the given static mask domains and graph, and does not certify the domains or the original opcodes.

The prediction reach is 114 most recent stores under every policy. Without explicit queue pressure, 148,715 detailed instruction events see over 114 outstanding stores and the peak is 384. At load rename, 1,127 latest overlapping producers are still unretired but beyond the prediction reach. For finite queues the new scheduler reserves a slot at each store rename and releases it after retirement, optionally capped at two releases per cycle. The corrected occupancy never exceeds the chosen physical depth and out-of-reach unretired matches vanish. Every scenario replays all responses and labels with that schedule. Scores still assume an isolated load's earliest issue and ignore response-induced rescheduling.

## Outcome

Entries give path minus writer counts over 329,421 measured loads. A negative count favors path for that metric. The first pair compares uncovered aliases at issue. The second pair uses a three-cycle grace period. Extra wait is summed excess delay over the true readiness, with no adjustment for overlap.

|SQ entries|All-input late|Constrained late|All-input after 3|Constrained after 3|Constrained extra wait|
|---|---:|---:|---:|---:|---:|
|Unbounded|119|−198 to −9|66|−115 to −9|6,097 to 6,268|
|114|290|−193 to −4|241|−106 to 0|1,174 to 1,345|
|96|265|−188 to 1|220|−106 to 0|769 to 940|
|64|201|−188 to 1|152|−106 to 0|604 to 725|

Limited release bandwidth preserves the main late-count conclusions at 114 and 64 entries. Leaving stack and vector special cases opaque restores strictly negative late-count upper limits of −7 at 114 and −2 at 96/64, with after-three upper −1. Each constrained interval pays positive excess wait, whereas the original all-input model gives negative excess wait. A single composite winner cannot be inferred. Parent interval containment and exact raw replication are checked in zstd_check.py. The independent static solver tightens after-three from −116 to −115 at the lower endpoint.

## Concrete upper endpoint

Only five store sites contribute late-count interval width on the default schedule. Address role 1 (first source only) maximizes both late metrics simultaneously. The main store at 0x5cfeb5761757 has 3,164 observations with the same address and same four-byte value 0x30. Its choice alone contributes −170 to 0. Three sites have RSP then a GPR as source fields, two have R14 then another GPR. All are consistent with an ordinary MOV encoding of the observed four-byte length. The [Intel encoding reference](https://www.intel.com/content/dam/support/us/en/documents/processors/pentium4/sb/25366621.pdf#page=36) and zstd_mov.log support the length check. Displacements in the illustrative assembly are examples, not recovered bytes.

The direct-endian, all-sources-used witness assigns address mask 1 to these five sites and a legal strict mask elsewhere when available. It reaches the table's upper late and after-three limits exactly. With same-cycle store release and predictor training, the witness gives −10, −5, +1 and +1 at the four depths. The finite-queue after-three tie remains. Additional mask coverage and optional length filtering are reported in zstd_roles.csv. A permissive mask set may include infeasible assignments, but this endpoint does not require an exotic role assignment at the five influential PCs.

## Commands

Run in audit/ with the staged trace and existing CBP reference header in ../frontier/cross/.stage.

```sh
python3 zstd_gate.py > zstd_gate.csv 2>zstd_gate.log
python3 zstd_roles.py > zstd_roles.csv 2>zstd_roles.log
python3 zstd_endpoint.py > zstd_endpoint.csv 2>zstd_endpoint.log
python3 zstd_check.py
for file in zstd_sites zstd_snips
do
    c++ -std=c++20 -O3 -I/opt/homebrew/include -L/opt/homebrew/lib "$file.cc" -lz -lzstd -o "$file"
    ./"$file" ../scratch/traces/spec26_phase2/777.zstd_r.sp1.0-16.zstprefix > "$file.log"
done
clang -target x86_64-unknown-linux-gnu -c zstd_mov.s -o zstd_mov.o
objdump -d zstd_mov.o > zstd_mov.log
```
