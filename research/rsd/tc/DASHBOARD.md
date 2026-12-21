# Branch history research dashboard

**Decision — hold the IEEE TC submission.** The state bound survived. The performance claim failed on new programs and against dedicated loop controls. No manuscript has been started.

[Research decision](DECISION.md) · [Experiment ledger](LOG.md) · [Novelty](PRIOR.md) · [Independent review](referee/README.md) · [Reproduction](README.md)

### Paired RSD cycles at equal predictor storage

Each entry is a geometric mean change in cycles relative to its named comparison. **Lower is better.** The 11 programs were unseen when the primary test was fixed. The final two rows are follow-ups on exposed data.

| Candidate and comparator | Earlier 26 | New 11 |
|---|---:|---:|
| Original P2 vs raw | −1.022% | +0.066% |
| P12 vs raw | −0.978% | +0.254% |
| P12 vs raw plus three-way loop | +2.091% | +0.778% |
| P12 vs raw, both with four-way loop | −0.225% | −0.040% |
| P12 vs raw, both with six rewired inputs | −0.987% | +0.056% |
| All periods through 12 vs raw plus three-way loop | +1.964% | −0.019% |

[Full results](run/summary.csv) · [Wiring sensitivity](parity/paired.csv) · [New workload checks](unseen/README.md)

### Findings and blockers

- [Proof](theory/README.md) — a 30-bit word preserves 29 recent updater bits and capped lengths through 157 under zero-padded reset. A finite reset changes the P12 cap to 147 under the specified movable-code rule.
- [Transfer](natural/README.md) — 809 fewer immediate replay errors become 283 more in RSD. P12 wins on one of eleven programs by cycles. The [57 x86 regions](regions/README.md) improve by 0.0266 MPKI but supply no cycle evidence.
- [Failures](shadow/README.md) — the observer wins on either fixed trajectory and loses when driving fetch. The [reference corrector](cbp/README.md) also regresses under stock settings.
- [Hardware](physical/README.md) — global-route P12 cell area rises 0.90% and the nominal internal path grows 1.04%. Slow-corner and electrical failures remain. The detailed routes stopped when Docker disconnected.
- **No active simulations.** The next decision is whether to pursue a theory and measurement contribution or require a positive performance result. Recommending a speedup would require a materially different design and a fresh test set.
