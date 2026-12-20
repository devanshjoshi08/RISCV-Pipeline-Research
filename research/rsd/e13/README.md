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

## Results and decision

All [432 simulations](../audit/verified-e13.txt) passed the raw checker. The first five programs account for 180, the six new programs for 216 and the repeated sort for 36. Each of 108 prior comparisons from 78 configurations matched. All summaries were reconstructed from raw logs. The checker exhaustively checked reported aggregate fields and the available trace prefixes. Only 4,480 of 29,044 training requests had detailed request logs. The [raw archive](../logs/raw-runs.tar.xz) includes the logs and register dumps. Use [extensions.sh](../extensions.sh) to rebuild the images and regenerate the runs.

**The interaction matters for the original gshare comparison.** On repeated sort, short history lost by 96,106 cycles under both native and full-PC loadtag. Restricting the latter's dependency mask to matching stores made short history win by 48,337 cycles. Six-bit dispatches with nonempty masks fell from 839,151 to 428 on those respective trajectories. Suppressing coincident discarded-store learning saved only another 2,371 cycles on the six-bit pair model and cost 834 cycles with ten bits. PC-only was fastest under every memory policy, including the extreme wait control. A changed ranking between two gshare variants does not by itself change the best available design.

**The external evidence is weak for the selective gate.** On six new programs it saved 126 cycles on six-bit slre, or 0.0614%. The other 23 cases tied. The same pattern held on the pair model. On the original five, the same gate improved six-bit sglib by 489 cycles and slowed PC-only sglib. The gate never changed the fastest branch predictor on any of the eleven. Delaying training to store commit saved 1.68% on ten-bit slre and 1.57% on ten-bit sglib, but tagged native was already substantially faster in both. Commit also cost cycles elsewhere, including on ten-bit picojpeg. See [all policy changes](effects.csv).

**Stronger evidence for a different memory-scheduling effect.** On tarfind, pair versus loadtag reduced cycles by 11.00–11.71% across all four branch predictors. The six-versus-ten winner flipped by small margins, from a 0.718% six-bit advantage to a 0.080% deficit. On ud the pair policy *increased* ten-bit cycles by 1.82%. On picojpeg it saved 1.28% with six bits but cost 0.23% with ten. Restricting waits to matching stores can affect execution considerably even when changing the branch predictor has little additional influence. This is consistent with the known cost of false dependencies. These counters alone do not separate register overlap, aliasing and subsequent speculation.

**Frequency of reversals.** The [registered comparisons](gaps.csv) use ten-bit gshare as the denominator. No external reversal cleared 1% on both sides. A [broader sensitivity check](pairwise.csv) compares all six unordered branch pairs across eight changes from native and eleven programs. It divides each cycle difference by the larger cycle count to make it independent of pair order. The 528 contrasts share simulations. There were 38 strict sign changes. Zero reached the 1% criterion in both directions. At 0.5%, two comparisons remained, both on ud, both with extreme always-wait or fixed-empty memory policies. This is a descriptive screen. It establishes neither a zero effect nor a statistical bound in a larger workload population.

**Material counterexample to any claim of complete independence.** The tagged predictor on ud was 0.53% ahead of ten-bit gshare under native learning but took 6.53% more cycles under always-wait. The paired advantage over ten bits under native was small. Practical impact depends on both which predictor is chosen and which memory policy will actually be deployed. Excluding those two extreme controls, the largest [cost of retaining the native winner](ranking.csv) on the eleven programs was 0.601%, on tarfind. Do not extrapolate this bound to longer applications or other cores.

[Analysis output](analysis.txt) · [Five exploratory kernels](old/summary.csv) · [Six additional kernels](extra/summary.csv) · [Positive control](sort/summary.csv)

Reproduction note. To resize the original sort dispatcher from two to five workers, both in-flight native jobs finished first. The new dispatcher validated and reused those two outputs and executed the remaining cases. The independent checker subsequently re-read all 36 raw sort cases. The archived script reproduces the grid from scratch.
