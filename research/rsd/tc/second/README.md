# What survived the second processor

[Research dashboard](../DASHBOARD.md) · [Compare the programs](results.html) · [Run ledger](ledger.csv) · [Initial plan](PLAN.md) · [Technical prior art](review/PRIOR.md) · [Closest work on key assignment](review/SPREAD.md)

**The strongest result is an exact limit on how little logic must change at the key outputs. The performance case remains open.** Two tag bits suffice to distinguish the entire target family at one fetch address, with every table row unchanged. The actual training streams show almost no remaining same-address ambiguity after a much simpler readout. The timing estimates and the stronger loop predictor make a general speed claim untenable.

## Test design

[The processor](core/README.md) is a pinned SoomRV out-of-order RV32 implementation. The native TAGE uses 4, 8, 16, 32 and 64 history bits. A separate native build controls for the selectable history logic. The 45 RSD images were already exposed. The [reference](inputs/README.md) accounts for a two-instruction startup difference between processors. The monitor compares PC, instruction and integer destination against the architectural trace through the first terminal self-jump. These are functional checks on exercised paths. System-level validation, Linux, long-running applications and all possible speculative paths remain outside this evidence.

The [dedicated predictor](loop/README.md) trades half the base table for 96 three-way loop entries, pending speculative records and replacement state. It spends 4,068 of 4,096 released bits from a 24,832-bit TAGE budget. It either overrides at exits only or at both bodies and exits. Reduced-base controls disable the override. The guarded version handles wraparound and dropped requests. A native update can still be lost, and recovery can discard a surviving branch in the redirecting packet. See [independent queue tests](loopcheck/README.md). Equal logical storage does not imply equal delay, access energy or layout area.

The [first new cohort](newapps/README.md) admitted nine of ten selected programs before collecting processor results. The tenth exceeded the instruction cap. [All 99 runs](validation/README.md) were [independently checked](independent/README.md). After changing the short readout, we chose [eight further programs](finalapps/README.md) for [confirmation](blind/README.md). All 120 logs and 36 shared comparisons passed a [second implementation](independent/BLIND.md). All 62 programs are now exposed. The new key assignments, fixed control and additional exit-only variants are exploratory on all three cohorts.

## Cycles at fixed clock

Equal weight per program, geometric mean of candidate / comparator minus one, expressed in percent. Negative favors the candidate. Full means both loop body and exit overrides. The backend on each side is identical unless specified.

| Comparison | Original 45 | First new nine | Last eight |
|---|---:|---:|---:|
| Joint vs native TAGE | −0.2030% | −0.4188% | +0.0943% |
| Exit-only raw vs native TAGE | −0.5041% | −0.5119% | −0.0426% |
| Joint vs raw, full | −0.0587% | −0.4303% | +0.1173% |
| Literal vs raw, full | −0.1561% | −0.1921% | −0.0179% |
| Quantized vs raw, full | −0.0220% | −0.0874% | −0.0227% |
| Fixed mask vs raw, full | −0.1242% | −0.0708% | −0.0198% |
| Literal vs raw, exit only | −0.0317% | −0.1766% | −0.0212% |

[Joint](core/summary.csv) saves 1,420 direction errors on the original 45, with 1,309 from cover and duff. A dedicated loop table already captures both. On the nine, joint improves only four programs. On the last eight, the preselected literal plus full rule improves four, ties three and loses one against full raw. It costs 0.09093% more cycles than exit-only raw and 0.04828% more than native TAGE. The [exit-only follow-up](exits/README.md) has zero median benefit for literal on the last eight.

A [separate portability test](reference/README.md) applies the readouts to a mixed history in the reference TAGE-SC-L’s 37-bit pair. There is no native 32-bit tap. At 24 million measured instructions per arm, literal adds 156 misses and 0.01755% cycles. Quantized saves 44 misses yet adds 0.01993% cycles. Both signs change with window choice. The twelve trace windows have prior exposure. These measurements test transfer to different semantics and remain separate from RTL cycles.

## What the mathematics buys

* [The stored encoding](encoding/README.md) keeps 63 recent bits recoverable in one 64-bit word and preserves the matching suffix length for lag 12 through 191. Joint additionally derives the 32-bit code through 159. Recovery operates on the actual supplied speculative history. A [shorter readout](quant/README.md) uses the raw 64-bit word with length capped at 63. It does not have the longer guarantee.
* [Exact sequential keys](minimal/README.md) require 64 accessible state bits for the specified observation. The [independent review](mincheck/README.md) proves sharp 47-input and 56-input identification lengths with the current output visible, for full keys and rows respectively. Raw reaches these lengths too. This result says nothing about a predictor that may approximate the keys.
* [Fixed remapping](threshold/README.md) erases the age dependence while retaining the eligibility test. The [key repairs](spread/README.md) and [row-preserving alternative](tag/README.md) distinguish every periodic template and clipped age at a fixed address. The [general bound](independent/TAG_BOUND.md) gives a feasibility test and a minimum number of modified tag positions. The [training census](census/README.md) tests why this stronger guarantee by itself fails to establish utility.

## Adverse and indirect effects

* [A sparse projection](fold/README.md) separates all 69 prescribed cases. It costs 0.223% cycles and 3,776 direction errors. The [independent frequency check](incidence/README.md) found little relevant traffic.
* In [COBS](cobs/README.md) changing an earlier packet saves 119 false positives at a later branch whose own logged key does not change. [Input changes](perturb/README.md) and [rotated address tags](rotate/README.md) alter the result. In [FastLZ](fastlz/README.md) the most improved block never qualifies at lookup or training. These are targeted interventions, with no estimate of prevalence.
* [RSD memory learning](memory/README.md) benefited in the average of four configurations under a four-request confirmation policy. The median change was zero in each. SoomRV lacks that same persistent table. It tests transfer of the branch encoding and cannot directly replicate the RSD memory intervention.

## Hardware limits

[Parallel recovery](parallel/README.md) reduces the serial joint logic estimate from 1,681.90 to 904.50 ps. A second seven-bit counter per copy reaches 788.86 ps at the cost of [6.99% more mapped area](checkpoint/README.md) over the parallel joint logic and two state blocks. The original parallel raw control is 650.35 ps. For the serial organization raw is 606.29 ps, [literal and quantized](quantcost/README.md) are 1,035.16 and 855.39 ps, and the [fixed mask](thresholdcost/README.md) is 706.72 ps. [Complete](spreadcost/README.md) and [two-tag](tagcost/README.md) add no history bits. Both exceed one nanosecond in the serial slice.

The separate [loop lookup](loopcheck/README.md) alone maps at 2,721.51 ps under ABC. It omits storage and updates. None of these figures closes a routed SoomRV core. Slice delays cannot be added or translated directly into a processor period. The earlier [RSD route](../physical/README.md) stopped at global estimates with slow-corner failures. A longer clock period of only 0.01788% would erase the primary literal cycle gain. No wall-time or power benefit is established.

## Reproduction

Run `bash check.sh` from this directory. It uses Python 3.10 or newer, Bash and a C++17 compiler. The [parent checks](../README.md) also verify the file manifest and preceding RSD experiments. Local study directories contain the input and tool prerequisites for fresh simulation, proof or mapping. The offline viewer is regenerated with `python3 -B inspect/create.py >results.html`. Counts in [the ledger](ledger.csv) include pilots and replays. They are jobs, never independent statistical samples.
