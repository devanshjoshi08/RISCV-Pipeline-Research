# Live-history sensitivity of a fixed-stream branch predictor

## Question and scope

Does moving an otherwise identical update across **one** subsequent conditional change predictions by exposing a newly trained counter, or by changing random choices? In the [CBP 2025 pinned TAGE-SC-L source](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l_192kb.h), prediction histories are saved and used again at training. MYRANDOM also incorporates the **current** path history and history buffer pointer. Even the allocation throttle that would leave a false candidate false consumes a draw. Reproducible execution at one seed does not ensure that two implementations see equivalent choices.

This is an evaluation and causal attribution result. An offline replay estimates a controlled effect holding the reference draw schedule fixed. It is conditioned on one trajectory and would not be deployable as a time-independent prediction algorithm. No generalized ranking reversal, performance improvement, or new common-random-numbers method is claimed. See the [closest prior work](../literature/random_draws.md), especially [semantic coupling](https://arxiv.org/abs/2603.11084) and [Seznec's discussion of variability](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h#L1135-L1146).

## Controls

- One reference instance per process. Verify immutable header hashes, mask the undefined PC shift modulo 32, wrap signed arithmetic, learn backward branch status only from past taken targets. Read the supplied correct-path stream. All older branches train in FIFO order when the next control transfer is at least 64 **macros** later or a misprediction flushes the queue. Trace histories advance on every control transfer. No wrong-path instructions. Nonconditional controls still update path history. See [the common interface](../branches/refbp.h). These macro positions do not correspond directly to hardware cycles.
- Six CBP25 member-zero first windows use 800k warmup. For all 14 SPEC26, 14 server, and 12 GTrace v2 architectural edge prefixes warm up 500k. GTrace programs and some server workloads overlap in origin. The nine-trace pilot additionally fixed LLVM, Renaissance-Finagle-Chirper and Charlie, leaving 37 named transfer cases. No independence assumption for overlapping windows or multiple interventions.
- Record at the static call site, dynamic conditional ordinal and callback phase (speculative history vs training). Verify the same correct-path macro ID, uniqueness and equal callback counts. Mode 0 native. Mode 2 records low seven bits consumed by each of six sites. Mode 3 replays with a counter-based fallback for absent draws, always counted. The unmodified, recording and replay arms have identical **response stream SHA-256** for every case, including label, prediction, hit bank, TAGE and alternative directions, score, confidence, and low 32-bit seed marker. Mode 4 hashes the macro, phase and site independently. Mode 5 substitutes saved history for live history only in the generator. Mode 8 hashes the consuming draw index. Each new generator has its own control. Modes 6/7 replay only TAGE allocation or loop sites. Missing counts for partial replay include other unmatched sites. Mode 1 in the early seed pilot keys a call ordinal to updates, with no separate speculative phase, and is excluded from mechanistic conclusions.
- Pair comparisons assert equal macro IDs and labels, and equal predictions, hit banks, scores and seed markers before the trigger. The provider_diff column refers to the logical hit-bank number, not full provider identity. The reported diff counts differing **direction decisions**. Saved errors are baseline minus treatment. Sum of absolute error changes aggregates absolute per-trial totals, not the number of changed decisions. For the earliest-trigger n=0 corner case a prefix check found an unintended flush toggle. It was fixed by guarding the requested threshold and rerunning the transfer panel.

## Results

| Perturbation | Trials | Native trials changed | Native direction changes | Sum absolute error changes | All-choice replay direction changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drain all before or toggle drain after, pilot | 54 | 52 | 45,242 | 1,086 | 0 |
| Same, transfer | 148 | 130 | 135,732 | 3,082 | 0 |
| Single pending update, first eligible | 44 | 43 | 47,672 | 1,334 | 0 |

For the first two rows, all-choice replay still changes 14 and 8 scores. Replaying just allocation sites leaves 5,327 pilot differences. Replaying only loop sites leaves 45,244. The perturbations never change prediction labels or branch direction inputs. An early drain and a post-branch drain toggle are distinct wider interventions.

For the last row, at the first eligible conditional after warmup + 100k macros the front pending event would be due exactly one macro later. Move **only it** across this conditional. Two windows have no eligible event (fp and sealcrypto). No immediate decisions change. The native direction divergence is often delayed (median 18,298 macros among affected traces). Net 54 fewer errors out of 310,794, with a maximum absolute per-case change of 159. Every first raw seed divergence at the paired trigger has matching draw index, event, site, phase and prior seed but different live history. All 44 occur at training-time throttle site 1. Low seven bits differ in 42, which need not change the gate. Mode 3 changes no directions or scores and has **zero** absent draws. The reverse experiment, recording the perturbed path and replaying it in the original timing arm, gives the same null with zero fallbacks on all 44. There are no direction changes under modes 4 or 8. Mode 5 changes one trajectory.

Prior mispredictions determine first eligibility, so five traces have different first qualifying events across generator variants. A second experiment starts at the latest such event on those five cases and verifies common eligibility. The full 44-case panel at aligned events yields 43/44 changed, 47,727 native direction differences and zero for replay, mode 4 and mode 8. The raw seed audit and reverse replay refer to the original, already matched native and tape arms.

## Policy robustness and utility

- [Prospective intervention design](TRANSFER.md). Suppress the first otherwise eligible allocation attempt after warmup + 100k. Either omit its usual two draws or consume and discard them. This is the same allocation decision with two different future random streams. Strictly opposite error signs occur in 18 of 45 pilot trace-seed pairs natively. On transfer there are 108 eligible out of 111. Native has 16 strict flips and 56 ties with at least one zero. A sequential hash has 25 flips and 42 ties. The semantic hash has zero flips by construction and 54 ties. Across the three transfer seeds native pooled savings are +181/+58/−66 vs −51/−50/−9. For every 256th eligible attempt the flip counts are 37/108 native and 39/108 sequential. These are small interventions with tiny, noisy *net* effects.
- Nine nominal 192 KiB predictors voting on the pilot reduce errors from a nine-seed mean of 71,095.1 to 70,223. This costs nine predictor copies. Using three 64 KiB predictors with disjoint seed triples yields 74,622/74,698/74,602 errors and wins against the large single-predictor mean on just one case. This is a generous offline vote with each member's own flush timing. The sizing helper counts loop bits twice. The nominal budgets are approximate. Park the ensemble.
- The [independent scheduler test](../audit/TRAJECTORY.md) reproduces a large timing-mediated effect in a full CBP scheduler in selected cases. The [prospective ranking panel](../audit/PANEL_RESULTS.md) preserves all six error winners. [Omitting locally unused draws](../audit/THROTTLE.md) also causes trajectory changes without general ranking changes.

## Reproduction

Prepare the [inputs](../inputs/README.md) and [architectural edges](../frontend/SCREEN.md). Set CBP_SRC to the folder containing both pinned headers. Run in research_20261223. The numerical summaries in the last three commands use archived CSVs only. Run materializing scripts in a fresh copy to retain old data. The hard-coded hash over the earlier gzip containers assumes matching gzip versions. Raw record SHA-256s identify the portable inputs.

```
python3 -B stability/run.py
python3 -B stability/tape.py --panel pilot
python3 -B stability/tape.py --panel transfer
python3 -B stability/one.py
python3 -B stability/reverse.py
python3 -B stability/common.py
python3 -B stability/actions.py
python3 -B stability/actions.py --transfer --seeds 3
python3 -B stability/vote_control.py
python3 -B stability/verify.py
python3 -B stability/report.py
python3 -B stability/action_summary.py
```
