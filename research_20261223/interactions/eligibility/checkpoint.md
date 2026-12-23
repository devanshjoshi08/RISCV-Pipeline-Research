# Independent Tango execution-feedback audit

Run from interactions with the archived [pilot](../../eligible/pilot.csv) scratch outputs. One Tango prefix, six policies. No simulator or source edits needed.

```sh
shasum -a256 -c eligibility/source_sha256.txt
sh eligibility/replay.sh
clang++ -std=c++20 -O2 -fwrapv -Deval_reference -DTRACK_RANDOM -I../scratch/eligible -I../stability -fsanitize=undefined -fno-sanitize-recover=undefined eligibility/tage.cc -o eligibility/sanitized.tmp
./eligibility/sanitized.tmp 2 0 0
```

[Standalone decoder](replay.cc) independently implements V1 control recognition, targets, DPC4 direct LRU with two ignored low PC bits, 12-bit-history indirect table, call-size RAS, and perceptron including speculative predictions even on nonbranches. Each fetched instruction looks up the BTB. This checker shares no simulator code. It verifies all conditional PCs, outcomes, guesses, forced directions, eligibility actions, service times, peak queue/context counts and completed stop ledger entries including nonconditionals. The stop ledger starts after 241,513 warm cycles, while BP times are absolute. All six policies agree exactly. [Cross-checks](validate.py) also match source stream hashes, counts by branch type in JSON, [pilot](../../eligible/pilot.csv) totals and SHA values. Warmup fetch runs through ID 500,487, adding 73 warm conditional events to the ordinal ROI of IDs 500,000 through 1,499,999. JSON reports post-warm simulation, whose end includes later fetches. Five arms have one uncompleted redirect each at run termination.

[Independent call sequence](tage.cc) shares the archived learner primitive and random numbering. It separates the prediction from the decision to retain metadata, reconstructs missing taken eligibility from completed redirects in the measurement window, enforces issue-after-recovery chronology and checks every predicted bit, raw TAGE bit and provider bank, even when recomputing a full SC look-up on tag-only updates. One exception to ledger-based recovery reconstruction applies after the ROI for the final unfinished suffix. The decoder matches all six traces exactly, with no learner UBSan error in a separate split-policy replay. Predictor primitives are shared, and execution timestamps are inputs. Those parts do not have independent implementations.

## Where the visibility claim needs qualification

* Of 151,829 ordinal-ROI conditionals, 50,779 have a nonzero target, 1,874 are taken with missing target, and 99,176 are missing-target NT. All 304 nonzero-target aliases are forced, including all 114 wrong targets on taken branches. The remaining 67 forced directions have zero target. They include 63 nominally hidden NT events that DPC4 detects through direction recovery. Across all arms 1,933 missing-target redirects comprise 1,870 taken and 63 NT, with four missing taken in the warm overlap. Nonzero target identifies opportunities for statistical direction prediction. Equating it with all program labels recoverable at redirection loses these NT observations. Firmware or hardware with no direction issued on targetless branches may avoid this particular case.
* Keeping the same set index but restoring both low tag bits changes 173 visibility decisions. Restoring both tag and index bits changes 2,386. The [earlier screen](../../visibility/probe.cc) uses 4K four-way mixed full-PC tags and only promotes on taken. Its independent reconstruction in this 1M window has 43,834 hits, 3,464 missing taken and 104,531 hidden NT. It changes 7,471 visibility decisions, split into 5,713 NT eligibility and 1,758 taken routing differences. The older published-in-workspace screen covers a different 2M window.
* DPC4 updates the indirect-history register and fallback perceptron on all conditionals, including those excluded from TAGE. Suppress invisible NT from both while holding the trace. The changes affect 54 conditional visibility decisions and 918 nonconditional miss decisions, with a net 552 more nonconditional misses on this window. The latter are entirely explained by indirect target hashing. The fallback perceptron alone flips 14,807 nonconditional directions before forced overrides, changing no nonconditional misses. Additionally, 27,467 nonbranches return nonzero BTB targets, including a total of 11,307 forced responses on nonbranches across all target values. The simulator recognizes nonbranches and ignores these predictions. This is a model assumption and an important caveat for a physically realizable front end.
* Predictor service at completion +2, consuming one training slot, is exactly reconstructed. No measured conditional follows an unresolved actual direction mistake before recovery. The pilot can omit a skipped branch before this branch executes, so 3,129 dual-recovery and 3,099 split updates become visible while some older skipped branch remains unresolved. The separate zero-cost discard barrier below blocks this behavior. Wrong-path cancellation and bandwidth remain unmodeled.

## Conditional-error sensitivity

BOTH trains both TAGE and SC on hits plus missing taken, SPLIT trains both on hits and TAGE only on missing taken. Coupled runs show 4,306 versus 3,891 hit errors, including 190 forced alias errors in both. Removing aliased hits from the score leaves the same −415 difference. Full-label (3,635) and hidden-negative base feedback (3,617) remain stronger accuracy controls on Tango.

[Replay variants](tage.csv) hold fetch and completion timestamps at policy 0 for both arms. Every variant grants the correct path immediately after each control. Wrong predictions may have resolved later under recoupling, so these are accuracy sensitivity checks with no independent IPC interpretation.

| Scenario | Change | BOTH | SPLIT | Saved |
|---|---|---:|---:|---:|
| 0 | Shared policy-0 schedule | 4306 | 3934 | 372 |
| 1 | Remove hidden NT from indirect history | 4328 | 3963 | 365 |
| 2 | Same except redirect-revealed NT | 4310 | 3925 | 385 |
| 3 | Full PC tags | 4126 | 3758 | 368 |
| 4 | Full PC tags and index | 4121 | 3745 | 376 |
| 5 | Never force direction with target zero | 4306 | 3934 | 372 |
| 6 | Block until earlier skipped events execute +2, free disposal | 4317 | 3949 | 368 |
| 7 | Both learners train and advance local history on forced NT redirects | 4295 | 3944 | 351 |

The observed accuracy difference survives these single-input tests. The effect has neither been established as independent of the learner family nor demonstrated to justify extra prediction or bookkeeping hardware.

## Independent six-bit recovery replay

```sh
shasum -a256 -c eligibility/short_sha256.txt
sh eligibility/short.sh
```

[short.cc](short.cc) independently implements the two single-bank arms. It retains the earlier reference learner for hits. It does not include seed.hh or the execution-feedback implementation. The original pilot model.cc hash was recorded separately before its short-arm extension and is not required by replay. Short-arm dynamic inputs are pinned above. 

At a redirect, take the pre-redirect six direction and six path bits from the restored history. Alternatively, in this reference, each taken control contributes two history steps, or three for an indirect jump, indirect call or return. Six low bits of each history therefore depend on at most three preceding taken controls. Each needs ten low bits of the original byte PC and one class bit. Given an original byte PC x and width w, for t in [0,w) append bit t of ((x << 2) ^ x ^ 1) to the direction suffix. Shift the path suffix one bit and XOR with (((x << 2) ^ x ^ (x >> 2)) >> t), retaining only six low bits. A pre-redirect suffix is then carried until service. This derivation depends on the reference's taken-only updates and addresses shifted by two. There is no requirement to checkpoint the full TAGE history on every unknown branch. Access to a restored history or a recoverable log of preceding taken controls, the PC and queue capacity are required.

For x equal to the current byte PC, with suffixes d and p, the first enabled tagged bank is logical 2. Simplifying the pair indexing yields

```text
tag  = ((x & 255) << 2) ^ d ^ (d << 1)
row  = ((x >> 9) & 2047) ^ ((x & 256) << 2) ^ ((d ^ p) << 1)
bank = (((x << 2) & ~63) % 10 + (((x & 15) << 2) ^ p)) % 10
```

For each arm, [short.csv](short.csv) records 221,461 exact index/tag assertions against full learner scoring. Each issued result, provider, raw direction and recovery action matches. The single-bank arm produces 3,987 observed hit errors, 343 tag matches, 1,408 replacements and 123 useful-victim skips. With hidden-negative base feedback the counts are 3,950, 344, 1,409 and 121. Four recoveries during overdraw lack real redirects. Of 1,870 post-warm redirects per arm, two happen at decode. Occupancy between recovery and service peaks at five including same-cycle overlap. A one-entry buffer discarding excess records loses 8 and 11 packets, respectively. Two slots lose five packets per arm. Timing effects of drops were not simulated. Median wait is two cycles, p95 is 2 or 12, maximum 1,770 for both. A one-cycle-prior tagged-bank read would compete with visible hit predictions on 157 and 149 occasions. The two prior cycles both conflict only once and four times, respectively. The earlier read can fall on the recovery cycle and precede an older update. This measure excludes wrong paths, other prediction reads, update sequencing and bank bypass requirements. It does not establish a free port.
