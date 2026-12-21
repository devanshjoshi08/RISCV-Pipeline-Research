# Should a fast predictor correct a lesson that turned out wrong?

**Do not advance to RTL.** A fast predictor that is always overridden by a slower one can avoid a redirect by agreeing with it even when both are wrong. In this model a repair can improve that agreement, but which repair helps depends on indexing and which writes are admitted. Neither policy survived the queue tests. The [hardware and prior-art review](PRIOR.md) also identifies effects forced by CBP's fetch stall.

## First test

We passively logged the reference TAGE-SC-L votes at prediction and outcomes at execution. All 12 ordinary logs matched stock. We replayed a fast 2,048-entry array of weakly not-taken two-bit counters, once indexed by PC and once by PC XOR eight prior slow predictions. The second index grants optimistic common history. The slow label becomes a training request after a fixed delay. Only an actual execution callback can generate a repair. Reads precede same-tick writes. On ties slow writes precede repairs, then sequence order applies. End-of-stream pending callbacks receive no fabricated outcome training.

| Training, two ticks | PC disagreements | XOR disagreements |
|---|---:|---:|
| Slow prediction only | 179,620 | 215,058 |
| Execution outcome only | 217,013 | 250,439 |
| Slow then one unit toward truth on error | 173,328 | 216,884 |
| Slow then two units | 221,918 | 263,429 |
| Repair only if still weak against truth | 176,331 | 213,537 |
| Repair only if strong against truth | 181,270 | 221,512 |

Weak repair improved five of six categories with PC indexing and all six with XOR. It lost to one unit on PC and fell below 1% on XOR. The [plan](PLAN.md) required both. [All delays and categories](summary.csv) · [Per window](runs.csv) · [Independent timeline reconstruction](audit/README.md). A disagreement is not an error in the final predictor. The replay changes neither its predictions nor core speed.

## Why the result depends on write admission

The [transition test](FOLLOWUP.md) enumerated every subset of three possible unit changes toward truth. Bit 0 permits weak against truth, bit 1 strong against truth and bit 2 weak toward truth. Strong toward truth saturates. Mask 5 updates both weak states. With unlimited writes its PC and XOR counts were 173,825 and 212,685. With one write per cycle, oldest first, XOR rose from 440,775 without repair to 518,607 with mask 5. It lost 943,463 slow writes while accepting all repair requests. Consequently some repairs applied to an update that had never been written.

The [next control](COLLISION.md) associated each correction with the actual write grant. This excluded 29,331 repair requests and reduced that same XOR count to 438,777. Giving the last slow label priority instead made linking redundant. CBP stops fetch on a wrong slow direction, so the missed branch already owns the last position and a later repair faces little competition. This is a model-specific scheduling effect.

[Original transition results](sensitivity.csv) · [All arbitration tests](limits.csv). In the latter, `single` is 0 for unlimited, 1/2 for oldest first, 3/4 for four banks, 5/6 for last first. Positive even values require the original write. The `repair` field counts effective state transitions on scored requests, including scheduled tail writes. `skipped` counts excluded unpaired requests. The unbounded and oldest-first results reproduce the first replay and prior controls where their rules coincide.

## Queue sensitivity

A [bounded FIFO](QUEUE.md) reserved one service per cycle. Incoming requests overflow at capacities 1, 2, 4, 8 or 16. Slow writes enqueue before repairs, with order within each class by sequence number. A linked repair requires the preceding slow update to have entered the queue. A weak condition is checked at service. [Per window](queue_runs.csv) · [All five depths](queue_summary.csv).

Policies 0 through 4 are no repair, unit repair, linked unit, both weak and linked both weak. At depths four and eight, linked unit met the two 1% comparisons in only one of four index/depth pairs. Linked both weak passed two. At depth four with XOR it gave 299,880 disagreements vs 304,266 for no repair. At depth eight it gave 241,101 vs 243,306. The latter improvement falls below 1% even before charging extra metadata. The capacity-one replay reproduces all matching port tests. No area or speculative path claim follows.

Run `python3 -B check.py`, `python3 -B ports.py` and `python3 -B queue_test.py` here. Pass the [capture directory](../README.md) to recompile all three replays. The 4,096 bits cover only the fast counters. Timing, banking, queues, branch ordering, metadata and slow predictor storage remain unpriced.
