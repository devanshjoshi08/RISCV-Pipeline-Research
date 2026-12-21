# Short history, delayed training and shared keys

[Dashboard](../DASHBOARD.md) · [Interactive comparisons](results.html) · [Reproduce](REPRODUCE.md) · [Experiment ledger](ledger.csv) · [Plan](PLAN.md)

**Keep the submission on hold.** The new encoding preserves distinctions between native keys at a fixed address. This property does not ensure better predictions or faster execution. We found cases where it improves an isolated counter and cases where a single unrelated update reverses the performance comparison.

## What changed

A prior [training census](../second/census/README.md) found little remaining same-address harm from truncating periodic history in a long bank. We next tested which tagged entry actually receives credit, extended the short banks, changed where the new bit enters the circuit and measured routed timing.

| Evidence | What it establishes |
|---|---|
| [Provider capture](probe/README.md) and [unit test](audit/README.md) | Across 62 programs in two configurations, 234 of 7,742,860 tagged updates found a different incumbent tag. Another 190 intervening replacements retained a matching tag. |
| [Training intervention](guard/README.md), [first event](first/README.md) and [independent review](review/README.md) | In rectpack, suppressing one stale counter update per arm moves literal minus raw from −1,226 to +2,185 cycles. Removing rectpack reverses the original eight-program mean. |
| [Short-bank test](window/README.md) | For W = 4, 8 and 16 compare adjacent W-bit windows of global history. XOR equality into the top row and tag bits on both ports. No additional stored history, extra combinational logic. |
| [Functional checks](apps/README.md) and [phase replay](external/README.md) | Six longer previously unused RV32 programs, 19.10M retired instructions and 3.28M conditional branches per configuration. All 60 passive phase replays reproduce the originals. |
| [Winning votes](votes/README.md) and [sharing](collision/README.md) | The pre-override provider has an active split on only 5.62% of served requests with Q. Greater static purity can cost adaptive errors. A remap without extra history changes inter-address sharing. |
| [Cost reductions](route/README.md) and [joint omissions](robust/README.md) | A row-only variant trails Q in every cohort. A tag-only variant leaves address functions unchanged but loses on all six longer programs. Two flags lose in every cohort against exit-only raw. |
| [Inversion](inverse/README.md), [counter bounds](bound/README.md), [periodic witnesses](cycles/README.md) and [TAGE RTL](maskcheck/README.md) | Formal limits separate key recovery, adaptive behavior and provider selection. Longer banks suppress all changed votes on the critical histories in the tested periodic family. |

## Performance at a common period

The comparison with an exit-only loop predictor uses the same TAGE arrays, 96 loop entries and speculative records. Both occupy 24,804 of 24,832 logical bits before common state. The implementation of the loop predictor, arrays and training ports matters for absolute timing. [Storage calculation](../second/loop/README.md).

| Adjacent equality vs control | Original 45 | Nine | Eight | New six |
|---|---:|---:|---:|---:|
| Ordinary TAGE, including the effect of adding loop support | −0.4516% | −0.6423% | −0.0846% | −0.4139% |
| Raw history with exit-only loop override | +0.0527% | −0.1311% | −0.0420% | −0.0473% |
| Raw history with body and exit override | +0.0246% | −0.1022% | −0.1507% | −0.0225% |
| Identically routed one-bit extension with exit override | +0.0237% | −0.0991% | −0.3251% | −0.0237% |

Negative values indicate fewer cycles using equal-weight geometric means. The six were held out at the [short-window freeze](window/PLAN.md) and exposed before later ablations. Against exit-only the six split three faster, three slower. SMAZ and Quadsort account for 417 of 421 net errors saved. Without Quadsort the body-cycle advantage against the one-bit extension shrinks to 0.000085%. Exposures across variants, placement plans, instruction counts and replay counts are not independent workload samples.

## Can the clock absorb the logic?

[Three matched pin plans](layout/README.md) and [three tag-only runs](wires/README.md) cover twelve detailed layouts in Nangate45. Each includes 483 flops, checkpoint loading, the history update, both key ports, comparisons and vote feedback. All twelve passed the recorded detailed-router checks and logic proofs. All slow-cell views failed setup and hold at 1.8 ns. The registers include test boundaries. Missing components include SRAM access, actual backup storage, loop circuitry and the rest of the processor.

| Variant vs raw | Typical routed setup change, three plans | Routed cell area, µm² |
|---|---:|---:|
| Raw | Reference | 4,474.65–4,479.97 |
| Literal | +29.73 to +33.32% | 4,836.94–4,842.53 |
| Adjacent equality | −1.13 to +6.36% | 4,462.95–4,466.41 |
| Tag only | +1.65 to +2.26% | 4,514.82–4,519.07 |

[Time sensitivity](timing.csv) multiplies the cycle ratio by max(F, variant setup) / max(F, raw setup) for assumed common path F. If both slices fit the existing clock, only cycle counts matter. For the six, Q permits 0.04737% additional period versus exit-only raw. With the measured slice alone limiting the period, modeled time changes by +0.734%, +6.305% and −1.173% in plan order. An assumed common 1,100 ps path still leaves the middle plan 3.637% slower. F is unmeasured. These scenarios test the required slack. They do not establish attainable processor frequency.

## Novelty and next decision

[Adjacent history tests](audit/SHORT.md) have direct precedent in H-Pattern. [BOOM](https://docs.boom-core.org/en/latest/sections/branch-prediction/backing-predictor.html) documents cancellation under history folding. [Vandierendonck et al., DATE 2006, `4](https://past.date-conference.com/proceedings-archive/2006/DATE06/PDFFILES/03E_4.PDF#page=3) use index and tag null spaces for invertibility. [Ma et al., IEEE TC 2006](https://hzhou.wordpress.ncsu.edu/files/2022/12/br_index.pdf) explore XOR indexing in prediction tables. [Linstadt, Figs. 6–7](https://patents.google.com/patent/US20160056842A1/en) describes embedding extra information in distinct check syndromes. Generic XOR remapping, adjacent comparisons and using redundant check bits are all weak novelty claims.

The narrower result identifies every usable single wire and all 83 of 136 independent wire pairs at W=16 for this fold. It characterizes possible children per key and which addresses can share them. Priority and utility beyond this implementation are unresolved. The earlier [TAGE-SC-L experiment](../second/reference/README.md) tested different readouts. It cannot establish Q's transfer to that predictor.

**Decision.** Retire unconditional variants on the exposed suite as performance candidates. The next useful test is whether harmful row replacement at a live provider can be separated from ordinary sharing *before* changing history. Require prospective evidence against a no-extra-history remap and an equally provisioned loop backend. A new confirmatory study needs fresh applications and a feasible integration path. No manuscript work is warranted.
