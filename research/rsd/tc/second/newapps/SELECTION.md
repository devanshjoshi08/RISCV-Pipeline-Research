# Frozen new-program selection

Selected before building or running the new programs, on 2026-12-20. This supplemental set uses ten C programs with no source-program name shared with the existing 45. The seven library drivers are new deterministic fixtures. The three TACLeBench programs extend an existing source suite. No predictor results enter selection, sizing, or verification.

| Candidate | Source | Intended structure and check |
|---|---|---|
| inih | benhoyt/inih | INI configuration parsing with callbacks and expected field bytes |
| nanoprintf | charlesnicholson/nanoprintf | Mixed integer formatting, expected rendered bytes |
| utf8 | sheredom/utf8.h | Valid and invalid UTF-8 scanning, scalar decoding |
| heatshrink | atomicobject/heatshrink | Streaming LZSS decompression, literal and overlapping references |
| cobs | cmcqueen/cobs-c | Byte framing at zero and block boundaries, both directions |
| minmea | kosma/minmea | NMEA position and status sentence parsing |
| cmp | camgunz/cmp | MessagePack binary object parsing |
| fft | TACLeBench kernel | Integer FFT, upstream inputs and check |
| iir | TACLeBench kernel | Recursive floating-point filter, upstream inputs and check |
| filterbank | TACLeBench kernel | Multirate signal processing, upstream inputs and check |

Accept every buildable freestanding RV32IM case with available permissive public source, reliable verification and deterministic replay within 64 KiB ROM and 128 KiB RAM. Require a failed check upon corruption of at least one relevant output. Use only functional instruction counts to size workloads. Target 300,000 instructions by repeating one deterministic work unit as needed, at most 128 times. Use a single iteration if already above target. Halve generated library input sizes if necessary to fit ROM, RAM or 2,000,000 instructions. Exclude non-scalable outliers, jobs below 200,000 instructions after 128 iterations, unverifiable cases, and jobs with unsupported instructions or memory errors. Record exclusions. No substitutions using performance. The 10M-cycle SoomRV timeout must be checked separately by the simulator owner. Functional traces have 24 bytes per retired instruction. Verification here does not run a predictor or the RTL.
