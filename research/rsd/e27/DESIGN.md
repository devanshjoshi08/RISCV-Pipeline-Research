# E27 · Adversarial controls after the E25 review

Before running, keep all 26 binaries and the fixed E23 k=22 design unchanged. The eight transfer programs have now been seen. Compare modes 30/31 along with three alternatives in the same 4,096-bit compact TAGE with 30-bit checkpoints. The latter are *adaptations* to this budget and backend. None reproduces an entire published predictor.

* 35 holds 22 raw outcomes and an 8-bit saturating count of same-direction continuations. The count is present on every lookup.
* 36 pairs 22 raw outcomes with an 8-bit saturating [IMLI-style](https://class.ece.iastate.edu/tyagi/cpre581/papers/Micro15InnerMostLoop.pdf#page=6) counter. A taken backward conditional increments it, a not-taken backward conditional resets it, forward branches leave it alone. Use the BTB target for lookup and the signed branch displacement at redirect. The extra comparison and repair signal are granted to the control. No corrector table.
* 37 packs the direction in bit zero, an eight-bit saturating run length minus one and three successive seven-bit saturating previous lengths minus one, inspired by [Neuro-PPM](https://jilp.org/vol9/v9paper8.pdf#page=5). The unobserved initial state represents one zero with default older lengths.

Repair a shared edge case identified by the independent review. If a valid taken unconditional in lane zero flushes a valid conditional in lane one, skip its speculative history and loop updates. Instrument the exact number suppressed. Repeat the E25 matched loop comparison on this same stream and move live-count resynchronization to before lookup on redirects and clears (serviced state through previous cycle). This remains approximate recovery. Report all results including zeros. These runs are sensitivity checks.
