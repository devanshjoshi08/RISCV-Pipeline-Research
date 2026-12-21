# CVA6 B/C performance experiment contract

This bounded experiment evaluates SGF history freshness under CVA6's existing
resolution-time predictor-update model.  It does not claim retirement-precise
predictor state.

Predictor state is microarchitectural.  A younger branch that resolves before
an older exception is known may temporarily update the PHT and resolved GHR,
even if that branch is subsequently killed and never retires.  No retirement
update path or predictor rollback hardware is included.  Profiles B and C use
the identical resolution-time update eligibility, kill qualification, PHT
training, initialization, geometry, PC indexing, BTB behavior, RAS behavior,
and host clear/recovery policy.  Their only intended difference is history
freshness: B indexes predictions with resolved/non-speculative global history;
C indexes them with speculative global history and restores speculative history
from its committed/resolved history on the same host recovery events.

The experiment requires all of the following:

1. B and C retire identical architectural instruction streams.
2. B and C produce identical benchmark outputs and terminal signatures.
3. Wrong-path and killed instructions never modify architectural state.
4. B and C use identical predictor-update eligibility rules.
5. Predictor state is cleared or recovered according to the same host policy.
6. Prediction checkpoint identity remains attached to the correct dynamic
   branch through stalls, redirects, and flushes.

The feasibility assertion that a branch later killed by an older exception
must never have touched predictor state is intentionally outside this bounded
model.  All other checkpoint, recovery-priority, and ownership assertions stay
enabled.  The benchmark harness additionally requires every eligible
conditional resolution to carry valid checkpoint metadata and checks that the
raw eligible-resolution count equals the predictor-update count.

The fixed B/C predictor has 64 two-bit counters initialized to `01`, a six-bit
history, and index `PC[6:1] XOR history`.  These parameters and benchmark inputs
are frozen before pilot execution.  No pilot result may be used to tune them.

The pilot gate is also fixed in advance.  CoreMark, branch-heavy, huffbench,
and crc32 must all pass architectural-stream and output/signature equivalence.
The SGF effect is considered measurable when at least one workload has a
nonzero B/C difference in eligible conditional-branch mispredictions or measured
cycles; the direction of that difference is irrelevant.  Only if both parts of
this gate pass will the unchanged experiment proceed to the full ten-workload
suite.

## Characterization observer

`SGF_CHARACTERIZATION` adds a testbench-only observer.  It has no DUT ports and
cannot drive prediction, fetch, recovery, or architectural state.  At every
accepted conditional it captures the dynamic sequence tag, PC, cycle, number
of unresolved older conditionals, lookup histories, PHT indices, counter
states, and predictions.  The sequence metadata already carried through the
instruction queue and scoreboard joins that record to resolution and exact
retirement.  A resolved record still pending when an older execute flush occurs
is emitted as eventually killed.

The observer records two deliberately separate comparisons.  Independent B
and C reference predictors have the same geometry and update eligibility and
are driven by the same host execution's prediction-accept and resolution event
stream.  This removes event-stream timing as a cause of their per-branch
differences, while remaining a counterfactual reference that never controls
the host.  The second comparison reads the active host PHT at the active lookup
history and at resolved history.  On a C-host run this is the direct counterpart
of the custom-core characterization monitor: both predictions use the same
SGF-trained table, so only the history-selected index differs.

Rows cover every raw resolved conditional in the marker-delimited interval and
contain an `update_eligible` field.  Predictor-training and performance
aggregates use eligible rows; ineligible rows remain available to audit
same-cycle kills.  The testbench asserts that the selected independent
reference exactly reproduces the functional B or C predictor at every accepted
branch, that equal active/resolved histories produce identical same-PHT
lookups, that modulo-tag slots cannot be reused while live or awaiting
retirement, and that sequence and PC ownership agree at resolution and
retirement.
