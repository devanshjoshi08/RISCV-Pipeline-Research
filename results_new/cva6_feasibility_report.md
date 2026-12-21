# CVA6 matched-gshare/SGF feasibility report

## Decision

**The matched B/C predictor and prediction-time checkpoint path can be added to
CVA6 without changing its pipeline, but the requested precise committed-history
guarantee cannot be met by this small resolution-time integration. Stop before
full benchmarking.**

The normal directed cases pass in both configurations. All eight tests produce
identical B/C architectural retirement rows and signatures, and the dynamic
sequence/checkpoint assertions pass through adjacent branches, a real issue
stall, a direction redirect, and a later exception. A decisive older-fault test
also exposes the boundary: a younger branch resolves and changes committed GHR,
then an older load exception kills that branch before it retires. Preventing
that update requires retirement-time training or rollback state, which is an
invasive change beyond this feasibility task.

No custom-core RTL was changed. No full benchmark or performance experiment was
run.

## Reproducible checkout

- Isolated checkout: `/Users/satya_anandh/Developer/cva6-sgf-feasibility`
- Branch: `research/sgf-feasibility`
- Upstream base: `81245a47fad8fe1a5d562d953ef2662e099def76`
- Selected target: `cv64a6_imafdc_sv39`
- Simulator: Verilator 5.052 with `--assert --timing`
- B build: `SGF_FEASIBILITY`, `SGF_SPECULATIVE=0`
- C build: `SGF_FEASIBILITY`, `SGF_SPECULATIVE=1`

The run scripts hash the pinned revision, all local core/manifests diffs, new
predictor source, testbench, and build flags before reusing a binary. The source
snapshot, patch, manifest, and test logs are under
[`cva6_feasibility/`](cva6_feasibility/).

## Matched B/C definition

Both configurations use exactly the same conditional predictor geometry and
policy:

| Property | B and C |
|---|---|
| PHT | 64 entries |
| Counter | 2-bit saturating |
| Initialization | `01`, weakly not taken |
| History | 6 bits |
| Index | `instruction_PC[6:1] XOR prediction_time_history` |
| Training entry | Resolved branch PC plus carried prediction-time checkpoint |
| Conditional population | Same frontend predecode in both modes |
| BTB/RAS/target behavior | Existing CVA6 behavior, unchanged and shared |

PC bit 1 is included because this configuration supports compressed
instructions. This differs from the custom core's word-aligned `PC[7:2]` hash,
but B and C remain strictly matched to each other.

**B** predicts from the resolved GHR. Prediction acceptance does not alter its
history. A valid conditional resolution shifts the actual outcome into the
resolved history.

**C** predicts from a speculative GHR and keeps a separate resolved GHR.
Accepted conditional predictions advance speculative history. Resolution
advances resolved history; a direction miss restores speculative history from
the resolved state including the actual outcome. Recovery has priority over
same-cycle younger speculative accepts.

Both modes train using the carried prediction-time checkpoint. This isolates
history freshness in B/C, although it differs from the current custom
baseline's live resolution-time training index. This is therefore an SGF-style
CVA6 experiment, not a bit-for-bit transplant of the custom-core pair.

## Metadata path

The minimum functional metadata is a six-bit pre-branch GHR plus a valid bit.
It is attached to every conditional instruction, including predicted-not-taken
branches, and follows the existing packed branch-prediction record through:

```text
frontend lookup
  -> instruction queue entry/rotation
  -> decode and scoreboard packed-record pass-through
  -> issue/operand register
  -> branch unit
  -> resolved-branch feedback
  -> checkpoint-indexed PHT training and GHR update/recovery
```

No stage, queue, scoreboard entry, execution rule, BTB, RAS, or redirect rule
was added or replaced. A simulation-only 16-bit dynamic sequence number and PC
tag travel with the same record. A 32-slot live-ownership table checks the full
sequence, PC, and checkpoint at resolution, so repeated instances of the same
PC cannot pass merely through a PC equality check. The selected core has fewer
than 32 simultaneously live frontend/scoreboard branch records.

Lookup preview handles multiple conditional slots in program order but is
independent of queue consumption. This avoids a combinational loop because
CVA6's consumption mask itself depends on predicted control flow. Only the
accepted conditional prefix updates clocked speculative history.

## Assertions and checks

The implementation and tests check:

- returned sequence, PC tag, and checkpoint match the accepted dynamic branch;
- an accepted later slot cannot skip an earlier conditional slot;
- a same-cycle older execute flush suppresses branch resolution/training;
- a direction-miss recovery overrides simultaneous younger prediction accepts;
- a squash sharing a valid resolution preserves the resolution's committed
  update;
- wrong-path marker instructions never retire;
- B and C have identical ordered RVFI rows (`pc`, instruction, destination,
  write data, trap) and terminal architectural signatures.

The standalone predictor test passes **32 checks**. It covers all eight
counter-state/outcome transitions, initialization, taken/not-taken training,
checkpoint indexing, two-slot lookup order, a partially accepted prefix,
stalled prediction, recovery against same-cycle predicted-taken accepts,
squash plus resolution, and clear priority.

## Actual-core directed results

`verif/sgf_feasibility/core_run_all.sh` builds the full `ariane`/`cva6` core
twice and runs hand-encoded RV64 programs. It does not substitute a behavioral
core or branch unit. The terminal store is observed through RVFI, so
write-back-cache timing cannot create a false pass.

| Test | Directed condition proved | B/C comparison |
|---|---|---|
| `taken` | Taken branch; weak-NT direction miss | Match, 6 rows, signature 11 |
| `not_taken` | Not-taken branch; correct direction | Match, 7 rows, signature 12 |
| `correct` | Explicit correct-prediction check | Match, 7 rows, signature 13 |
| `mispredict` | Explicit taken direction miss | Match, 6 rows, signature 14 |
| `back_to_back` | Adjacent conditionals: correct NT then taken miss; sequences 0 and 1 | Match, 7 rows, signature 15 |
| `stalled` | Branch held at the actual issue head for four clocks | Match, 6 rows, signature 16 |
| `branch_followed_exception` | Branch followed by illegal-instruction exception (cause 2) and trap handler | Match, 9 rows, signature 18 |
| `late_fault` | Older misaligned load (cause 4) kills an already-resolved younger branch | Match, 9 rows, signature 19; exposes blocker |

All eight comparisons passed with assertions enabled. The raw final run is
[`core_run_all.log`](cva6_feasibility/core_run_all.log); per-mode logs are in
[`logs/`](cva6_feasibility/logs/).

The stall is a real issue-stage stall: the test waits for a control-flow
instruction at `issue_entry_id_issue[0]`, forces `stall_acc_id` for four rising
edges, verifies the branch remains at the issue head, then releases it.

## Precise killed-branch failure and stop boundary

The `late_fault` result proves the unresolved ownership problem:

```text
cycle 280: younger branch resolves, sgf_resolve_valid=1,
           committed GHR before update = 00; branch never retires
cycle 281: committed GHR = 01
cycle 281: older misaligned-load exception commits, flush_ex=1
```

Both B and C show `branch_resolved=1`, `branch_retired=0`, and
`ghr_update_before_kill=1`. The exception's native predictor clear subsequently
resets predictor state, but that does not satisfy the requirement that a killed
branch never update committed history. PHT training is exposed to the same
resolution-before-retirement problem.

The current same-cycle `flush_ex` gate correctly blocks a branch killed in the
same cycle. It cannot retract an update made one clock earlier. CVA6's in-order
commit does not imply in-order completion: an independent younger branch can
resolve while an older load exception is pending.

Meeting the universal guarantee requires at least one of:

1. carrying branch outcome, PC, and checkpoint through the scoreboard to train
   and advance committed history only at retirement; or
2. keeping rollback/undo state for every resolved but unretired branch and
   restoring both GHR and PHT effects on an older exception.

Either choice extends the modification into commit/scoreboard ownership and is
more than the small frontend metadata adapter requested here. The existing
instruction queue and scoreboard can carry the prediction checkpoint cleanly;
the blocker is the definition of "committed" at resolution, not checkpoint
transport.

## Answers to the feasibility questions

1. **Can B/C be implemented cleanly?** The matched prediction algorithms and
   checkpoint transport can. A fully precise committed-history version cannot
   be implemented cleanly at branch resolution.
2. **What exact files changed?** See
   [`cva6_modified_files.md`](cva6_modified_files.md) and the captured source
   manifest.
3. **Does checkpoint ownership remain correct through stalls and flushes?** It
   remains attached through the tested queue/scoreboard stall, adjacent
   branches, direction redirect, and later exception. Same-cycle killed
   updates are suppressed. A previously resolved branch can later be killed by
   an older exception after it has already updated predictor state.
4. **Is the modification small enough to proceed to full benchmarking?** **No,
   not under the stated killed-branch requirement.** Proceeding would benchmark
   a resolution-committed approximation. A retirement or rollback design must
   first be explicitly authorized, implemented, and revalidated.
