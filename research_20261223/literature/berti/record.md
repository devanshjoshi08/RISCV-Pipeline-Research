# Clock-origin check on DPC4's per-page Berti

2026-12-23. Two selected single-core prefixes. The [DPC3 design, §3](https://dpc3.compas.cs.stonybrook.edu/pdfs/Berti.pdf) explicitly budgets approximate 16-bit timestamps. This check concerns [DPC4's implementation](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/prefetcher/berti/berti_aux.cc#L170-L222). It does not evaluate the separate [MICRO22 local-delta design](https://webs.um.es/agustin.navarro/PDF/22/22_MICRO.pdf).

## Isolated example

`micro.cc` invokes the unmodified DPC4 helper object. Requests to offsets 8, 10, 12 and 16 in one page occur 60, 20, 14 and 10 cycles before demand fill for 12. No prefetch was issued. The [fill rule](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/prefetcher/berti/berti.cc#L293-L327) chooses demands at least two demand latencies earlier. Only offset 8 qualifies, giving +4. With 16-bit wrap between cutoff and newest request the helper returns −4 first. Across every possible clock phase, 18 of 65,536 first strides reverse, all at phases 10 through 27 for this timing. The result is in [micro.txt](micro.txt).

The helper stores masked request time and immediately returns unmasked subtraction in `l1d_get_latency`, making the following wrap correction unreachable. The reported latency at fill 65,550 is 65,550 rather than 14. Reducing the cutoff modulo 65,536 eliminates that multiple of a period. The comparison is still incorrect. It adds a period to the cutoff only after the backwards search observes a timestamp wrap between two *requests*. When the cutoff itself is just before the wrap, the newest subsequent request has a tiny timestamp and erroneously qualifies. Fixing the subtraction alone need not help.

## Matched simulator controls with original burst logic

**Conditional results.** These runs predate identification of out-of-range shifts in separate burst-generation code. They characterize one compiled executable. Prefer the subsequent guarded comparison below.

The one-core full-bandwidth baseline has the existing [scheduler correction](../../correction/unscheduled.diff) and original perceptron. Only the two Berti clock reads shift together. The simulator clock and other modules are unchanged. During the instrumented zero-shift run an independent request array queries the stock helper at +32,768 on the same request history and cutoff. Both candidate lists truncate at the first zero as in the real caller. The observer applies the two choices on independent copies and counts changes to current-page stride/counter or LRU state. This local counterfactual holds later requests fixed and does not model different invocation counts due to sentinel tests such as a zero latency. Counts with `shadow=0` are disabled.

| Prefix | Clock 0 cycles | +32,768 cycles | Change | Changed queries during warmup | During measurement | Changed local states during measurement |
|---|---:|---:|---:|---:|---:|---:|
| Tango | 2,421,013 | 2,420,322 | −0.029% | 0/3,961 | 6/9,412 | 6 |
| Whiskey | 1,630,525 | 1,626,747 | −0.232% | 0/8,493 | 27/10,355 | 23 |

The zero-shift observer reproduces the complete normalized ROI JSON of both stock runs. Tango at +1 and +65,536 also reproduces the same JSON. The wide control stores unmasked request/prefetch times and compares against the full cutoff. Two origins +65,536 and +98,304 agree exactly in both wide runs, at 2,411,540 cycles on Tango and 1,632,473 on Whiskey. Differences from stock have opposite signs. The positive offsets also avoid negative early cutoffs for short latencies. Wide is a sensitivity control with potential early-cutoff and capacity differences, not a proposed equal-cost hardware repair.

Both traces reuse the existing 500k warmup and 1M detailed input slices. No frozen prediction stream was used. Measured instruction counts and aggregate branch errors match across arms within each case. This establishes clock-phase dependence, with no observed direct warmup-query changes for the tested offset. It cannot attribute any separate predictor ranking reversal to this effect. The two traces are selected and no general direction or frequency follows.

## Guarded comparison

After the independent audit uncovered the [burst issue](burst.md), apply the exact [four lane guards](../../audit/zig_valid.diff) while preserving the above observer and clock shifts. [Guarded results](valid.csv) show an origin effect independent of those invalid shift expressions. Both signs differ from the original runs.

| Prefix | Clock 0 cycles | +32,768 cycles | Change | Changed queries during warmup | During measurement | Changed local states during measurement |
|---|---:|---:|---:|---:|---:|---:|
| Tango | 2,420,977 | 2,427,613 | +0.274% | 0/3,930 | 15/9,315 | 15 |
| Whiskey | 1,610,947 | 1,624,451 | +0.838% | 1/8,491 | 46/10,276 | 44 |

The two guarded wide origins on Tango both yield 2,427,142 cycles and identical complete normalized ROI JSON. The measured branch errors within each guarded pair are equal at 29,779 on Tango and 6,054 on Whiskey. The first changed state on Whiskey occurs during warmup at cycle 131,231. This comparison changes clock origin throughout both phases. It does not isolate warmup causation, prove the same branch sequence, or estimate the effect of an ordinary one-cycle shift. The 16-bit time approximation is explicit in Berti's design, so a wide correction is a diagnostic baseline.

## Reproduction

Requires the existing pinned build in `../../scratch/champ/{dpc4,build,guard}` and `../../scratch/timed/{tango,whiskey}.trace` from the project pipeline. From this directory run the following. Compare numeric columns and ROI digests to [phase.csv](phase.csv). Executable hashes may depend on compiler and build paths. The original raw logs are local in `scratch`. Use `--read` to regenerate tables from them without a new run.

```sh
python3 -B build.py
scratch/micro | cmp - micro.txt
python3 -B run.py --control tango > scratch/tango.csv
python3 -B run.py whiskey > scratch/whiskey.csv
{ cat scratch/tango.csv; tail -n +2 scratch/whiskey.csv; } | cmp - phase.csv
python3 -B valid.py > scratch/valid.csv
cmp scratch/valid.csv valid.csv
```
