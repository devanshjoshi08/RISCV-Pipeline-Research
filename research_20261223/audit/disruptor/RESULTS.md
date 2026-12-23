# Disruptor pilot

See PLAN.md, pretrial.sha256 and table.csv. Real 4.0.0 next, publish and SequenceBarrier semantics. Java 26, M5, no affinity, no per-event clocks. Every consumer reads every payload. All 1440 randomized rows and 160 separate stock rows including warmup passed producer-vs-consumer sum, cursor, gate and final capacity checks. The generation flag uses the original ring capacity, preserving wrap semantics. 24 measured pairs per cell across three JVMs in the modified binary. Eight stock rows per cell from one JVM, included for magnitude only. Each uses 262144 events.

|Topology|Median paired packed / ×17 times, range over 0 and 48 serial producer steps and 1/2 consumers|Packed / ×16|
|---|---:|---:|
|1024, one producer|1.000–1.013|1.033–1.071|
|8192, one producer|0.997–1.003|1.091–1.162|
|1024, two producers|0.999–1.035|0.997–1.026|
|8192, two producers|1.003–1.031|0.999–1.014|

The equal-capacity ×17 trick does not survive a strong comparison. Example, two producers, one consumer, 1024 slots, zero serial steps. A 1.035× paired gain over packed in the same binary corresponds to 61.75 ns/event vs 60.90 in unmodified stock. Broad 2P effects are small or noisy. The 16× flag array costs 512 KiB instead of 32 KiB for 8192 slots. The material ×16 gains occur in the one-producer case where a proper single-producer sequencer would avoid the availability array altogether. Both 1P layouts run mostly single-event batches with many empty waits. No handoff attribution or production benefit established.

End-to-end loop includes producer reservation, payload update, publish, contiguous barrier scan, consumer checksum and gate set. No event handler or dependency graph. One shared long per slot in a separate array permits payload sharing. Gating cache, cursor atomics, adaptive batching, JIT and placement affect timings. The method is an applicability challenge. Permuting slots itself has earlier work in [Folly MPMCQueue](https://github.com/meta/folly/blob/main/folly/MPMCQueue.h#L1098-L1138) and [SCQ](https://rusnikola.github.io/files/ringpaper-disc.pdf#page=5).

## Rotation challenge and specialized single producer

At 8192 entries, 21 matched observations in each of eight cases, same index arithmetic for all within-run controls. The equal-storage 4-bit rotation retained 0.994–1.008× packed performance. The padded layout reached 1.058–1.116× for 1P and 0.999–1.028× for 2P. Across 32 separate 1P observations per case, stock SingleProducerSequencer did the same work at 19.6–35.5 ns/event vs 86.7–96.4 for padded and 96.4–100.7 for packed MultiProducerSequencer. This eliminates the one-producer justification for pursuing the layout. The median successful batch was 2.0–3.1 messages on the dedicated single producer and about 1.0 on the multiple-producer protocol. See rot.csv, ROTATION.md and rotation.sha256. 
