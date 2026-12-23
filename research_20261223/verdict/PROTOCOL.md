# Can two complementary early outcomes survive prefetching?

10:30 UTC. Follow up the [conditional compare screen](../interactions/flags/). In fp_1_0 the sequence of PCs ending in 5eec–5efc is consistent with comparing center t to two 32-bit samples a and b. First compare t vs a. If t>a, compare t vs b, else substitute NZCV 4. A branch on unsigned LS tests t≤max(a,b), with a signed LE variant observationally identical because all inspected values are nonnegative and small. This is a description of trace values. No opcode is recorded.

A false first predicate suffices before b arrives. The second comparison might also force the branch while a is late. Full flags still have to commit. A direction signal and the architectural flags have different dependences. Check that the old, data and combined paths are valid before valuing any early redirect. Include normally scheduled execution and a conventional software alternative. The favorable sites are post-selected. Adjacent fp_1_1 and fp_1_2 are related slices, not independent programs.

The first diagnostic shows exactly eight signed neighbor address differences. A center stream walks 8-byte cells, with an apparent row length of 64,000 bytes. Test a 3-stream compiler-assisted prefetch of the center line and rows above and below it, initiated by the center load once per line. Compare against no prefetch, next-line, and center-only. The intent is to distinguish a property of conditional compares from a regular memory pattern. Report memory traffic and merge delays. Keep timing a correct-path screening model with actual issue-time accesses and fixed predictor decisions, limited execution bandwidth and finite MSHRs. Charge a separate extra compute operation when speculating on the second comparison. Early redirect never retroactively changes an older memory operation.

## Independent results · 10:36 UTC

The first windows have 39,539, 39,392 and 39,323 complete focal branches in their respective 2M measured intervals. All match the integer max test. All tested first-stage and second-stage NZCV nibbles also match. The scanner excludes an initially incomplete chain and a threshold register without an observed nonzero value. It keeps a trailing first comparison even if the window ends before its consumer. The independent timing generator uses an observed threshold definition and checks exact symmetric offsets, adjacent producer positions and 31-bit bounds. Over 158,000 center occurrences per measured window, fewer than 21 transitions per window differ from a +8 increment. [Input and decisions](input.csv) and [data inspection](inspect.txt).

The [simulator](sim.cc) keeps conditional predictions fixed from the [NG wide variant](../branches/ng_source.py) at a 64-macro feedback lag drained on a miss. It issues six oldest ready macros per cycle among 384 in flight, with up to two loads, one store and two controls. Rename and commit are six-wide. No separate issue-queue capacity. Each redirect holds younger rename until resolution plus 10 cycles. The baseline uses all register producers and the last preceding same-line store for loads. One-cycle operations except 3-cycle FP/slow integer bins and modeled data service. No wrong path, i-side cost, translations or coherence. Data caches are 8-way virtual 32, 512 and 8,192 KiB with LRU recency, 4/13/42/170 cycles, 20 L1 pending misses, 64-byte DRAM transfers four cycles apart. Cache tags reserve on issue and blocked lines merge. Non-blocking store allocation posts at execution. Pending slots are held through fill. Prefetch has a 24-entry queue, at most one spare load slot, and yields the last two miss entries. This does not charge decoding compiler hints, recognizing PCs, or physical page crossings. It is a model of possible overlap only.

Mode 1 substitutes complete literal flags as soon as old flags suffice. Mode 2 attempts an independent comparison in a free issue slot when the branch has been renamed, is predicted NT, and the ordinary flags instruction is not ready. Both success and failure cost a slot. Only a data result guaranteeing taken can release the branch. All normal flags and load completion obligations remain. Mode 3 combines them. Branch miss counts remain fixed, so the predicted NT gate does not access the actual result. [Timing](panel.csv), [sensitivity](sensitivity.csv), [summary](results.txt).

| Demand and prefetch rule | Combined cycle reduction | Sample load latency |
|---|---:|---:|
| Demand only | 4.85% | 37.8 |
| Next line for every demand load | 3.51% | 20.4 |
| Center stream only, lead four | 5.81% | 36.6 |
| Three regular streams, lead four | 0.86% | 5.0 |
| Three regular streams, lead twelve | 0.28% | 4.2 |
| Three regular streams, lead 32 | 0.23% | 4.0 |

The 3-stream lead-12 arm alone drops baseline cycles from 7,343,372 to 3,346,603 over the three slices, with 177,489 prefetch requests past L1, 104,894 consumed, 463 consumed late and 59,650 last-level reads in total. Issue-time sensing has access to program-specific offsets and ignores software overhead. [Generic comparators](generic.txt) use no site identity or array layout. Mode 4 on every demand sends one fixed-offset request, 5 sends several following lines, 6 uses sixteen nearby positive stream cursors, 7 confines its predictions to the same 4 KiB page. A 32-line-ahead cursor yields 3,497,230 baseline cycles, 141,949 sent and 0.80% further short-circuit savings. With page restrictions and lead 12 the savings are 1.23%. These are simple pressure controls. There is no broad new prefetch design claim. The independent [software control](../interactions/flags/split.csv) further weakens the hardware case for one unusual branch.

```sh
sh verdict/inspect.sh >verdict/inspect.txt
python3 -B verdict/generate.py
python3 -B verdict/test.py
python3 -B verdict/test.py sensitivity
python3 -B verdict/report.py >verdict/results.txt
python3 -B verdict/stream.py
python3 -B verdict/report.py streams >verdict/generic.txt
```
