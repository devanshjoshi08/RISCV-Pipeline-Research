# Downstream transfer under unchanged branch directions

Run python3 zig_transfer.py > zig_transfer.csv 2> zig_transfer.log. Policy 5 reproduces the local executable by explicit masked shifts. Policy 6 rejects invalid burst offsets. All four runs use the native archived B issued stream at every ordinal, with normal branch-stop logic. Neither workload required tail label fallback. Both masked runs exactly reproduce the uninstrumented native JSON and recovery hashes. The trace prefixes contain no high-bit effective addresses.

|Detailed 1M|Invalid accepted bursts / total|Top-bit accepted|Forwarded by L1D|Pythia callbacks|Pythia children accepted|Masked cycles|Guarded cycles|
|---|---:|---:|---:|---:|---:|---:|---:|
|Whiskey|2,124 / 11,905|1,148|140|140|113|1,477,580|1,476,973|
|Sierra.a.3|327 / 3,225|187|94|121|80|2,870,174|2,868,029|

Guarding removed all observed top-bit requests in warmup and detailed phases. Detailed callbacks include cache retries and must not be interpreted as distinct arrivals. None of the high-VA detailed callbacks explores randomly. Pythia’s greedy action path still learns and generates children on these requests. The cycles differ by 0.041% and 0.075% respectively. This generalizes the invalid traffic and downstream activation symptom, not the unusual size of the Tango schedule effect.

The raw page counters include each physical page observed on top-bit virtual-address L1D lookups. A preliminary assertion checking for a unique frame across all access types failed. The first five pages are page-table reads (non-prefetch, offset 0xff8), followed by one terminal data page for prefetches. The CSV pfn field is the first observed page frame, zero here, and n_pfn counts all six distinct frames. The prefetched data mappings in zig_transfer.log are the entries marked PF=1. In Whiskey it is physical frame 0xca706, and in Sierra.a.3 it is 0x844afb. LLC fields are counters of prefetch lookups and accepted miss forwards on this page set including physical-only children. They are not direct labels for a unique cause or DRAM read completion. Detailed LLC sent counts are 27 and 37 respectively. Distinguish direct high-bit request counts from all traffic in this broader page set.
