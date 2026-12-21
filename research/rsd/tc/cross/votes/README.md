# Service coverage and immediate counters

[Diagnostic plan](PLAN.md) · [Capture](patch.py) · [Independent key computation](count.cc) · [Per-program counts](programs.csv) · [Totals](summary.csv) · [Effect of sharing](../collision/README.md)

All 12 replays reproduce their original logs exactly after removing the new records. Both configurations supply 3,275,625 requests over six images, four short of the retired conditional total at the stop point. The checker reconstructs all three short keys on every request. When training is regular and the saved offset matches, the hardware monitor also checks the restored history against that saved at prediction.

| Mode | W | Windows equal | Regular winning bank | Of those, equal | Pre-override errors on equal subset |
|---|---:|---:|---:|---:|---:|
| Exit | 4 | 966,071 | 515,189 | 106,393 | 1,245 |
| Exit | 8 | 868,515 | 557,643 | 152,942 | 749 |
| Exit | 16 | 645,896 | 240,453 | 14,609 | 672 |
| Repeat | 4 | 966,071 | 540,809 | 49,928 | 784 |
| Repeat | 8 | 868,515 | 435,661 | 105,389 | 969 |
| Repeat | 16 | 645,896 | 260,306 | 28,680 | 607 |

A request can satisfy multiple equalities but can have only one winning bank. On 183,997 regular repeat requests (5.62% of all served), that provider is a modified short bank with the flag set. For exit, 273,944 would qualify. An unavailable or longer provider, a changed alternate or interference can still affect another prediction. These subsets differ between designs, so differencing their error totals gives no causal estimate. `overridden` counts differing votes among **all** regular wins of the specified bank, irrespective of the flag.

## Held-stream diagnostic

Give every packet address its own unlimited map indexed by the native key, optionally split by adjacent equality or the next older bit. Update a two-bit saturating counter immediately on each request, ignoring bank selection. `minority` is the error of the best constant label per key. It bounds only a fixed per-key decision. `start0` through `start3` are adaptive errors from all four common initializations. Every program starts cold.

On the exit stream, averaging the four starts, equality saves 3,664.25 errors in the 4-bit model while the older bit adds 1,738.75. At width 8 the older bit saves 4,708.25 versus 2,088.75 for equality. At width 16 equality saves 442 while the older bit adds 194.25. These isolated single-bank tests overlap. Summing them would count the same stream multiple times. A real TAGE table must also win selection and retain the entry long enough to use it.
