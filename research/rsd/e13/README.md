# E13 · Test design and counters

[Registered contrasts](DESIGN.md) · [Instrumentation](policies.py) · [Runner](run.py) · [Independent checker](../audit/verify_e13.py)

The 12 images comprise five original Embench kernels, six further kernels, and the original repeated sort. Each image runs on four branch predictors with the E8 update paths. These paths have unequal training resources, which E12 and E14 study separately. Every test compares the same image, architecturally retired work, 32 integer registers, exit PC, and zero contents of the unused FP registers. The comparison starts from reset. These are full-core cycle counts under simulation, including startup. There is no inference of clock speed or energy.

| Memory policy | What changes |
|---|---|
| native | Stock 1,024 wait bits with no aging |
| selective | E8 suppresses learning when a simultaneous branch redirect covers the triggering store |
| sweep | One rotating maintenance opportunity every 64 cycles on available write slots |
| empty | Hold the table at zero with ordering checks and recovery active |
| commit | Defer native-table training until the conflict's store retires |
| wait | Set the wait prediction on every scheduler load-class dispatch |
| loadtag | At dispatch match the full load PC in a 64-entry table and wait on all older unissued stores |
| pair | As in loadtag, restrict the store mask to entries matching the learned store PC |
| pairgate | As in pair, additionally apply selective training suppression |

The two tagged memory policies use a direct map at PC bits 7 through 2 with full load and store PC equality and a valid bit. Last conflict replaces the mapping. They update on the original pending request edge and read the pre-write state at dispatch. The matching logic also handles preceding stores within that dispatch bundle. The model is intentionally optimistic about tag and store-mask timing. It adds full-PC storage, a store PC per issue queue slot and comparisons. It is not a Store Sets implementation. The cleanest contrast for store selectivity is pair versus loadtag. Comparing either with native also changes capacity, aliasing and lookup timing.

Commit mode associates a request with the active-list index of its store. New dispatch clears stale metadata in that slot. A committing match requires the same store PC and serial number. The model asserts at most one deferred update per edge. A second violation by the same store can overwrite an earlier pending request. A successful store can still have conflicted with a discarded load. Commit mode changes both recovery-path eligibility and training time.

## Reading the measurements

- Requests count violation notifications. Writes exclude maintenance. For pair and loadtag, the counter follows the mirrored native enable. The paired table sees the same enables. The wait diagnostic still trains the unused background table.
- Retired requests count marked store retirements. A recovery can precede retirement, and a later flush can discard the store. The recovery counter can include other next-PC redirections. Neither their difference nor the difference between requests and writes is a count of branch-caused conflicts.
- Dispatch loads use RSD's scheduler classification, including speculative operations and non-store memory-class slots such as fences. Flagged means the predictor marked that slot. Nonempty masks count marked slots with candidate older stores. Edges count candidate dependencies before union with register dependencies. Unfiltered edges count the candidates before store-PC matching on that same path. None of these is a stall-cycle counter.
- The raw checker tests full totals, original controls, and selected traces. Detailed per-request logs cover the first 40 requests, with shorter write prefixes possible for commit. All skipped events have separate intersection records. Full counters continue past the logging limit.
- In gaps.csv, negative means the first predictor uses fewer cycles. Each sign flip is relative to native. The 1% screen requires both margins to clear the threshold. In ranking.csv, cost_native_choice_pct means the cycle cost of keeping the winner from native on this same image when changing policy, versus choosing the fastest predictor separately. It is a hindsight diagnostic. In effects.csv, a negative change favors the test policy. Results summarize complete samples, with equal program weighting and no mixing of positive control and holdout.
