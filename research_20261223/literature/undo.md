# Can the address queue preserve overwritten pointers?

2026-12-23. Park. A load such as `ldr x0,[x0,#imm]` can destroy its own base. If the old physical register has no pending readers it could be released while the access's virtual address and decoded immediate still allow precise restoration. An earlier address user might support the same trick. The incremental opportunity is small after a simple value compressor.

All entries are percentage points of incremental live integer register-cycles. The first column counts release with a free exact backup after all local readers have issued. The second counts the part fitting a signed or unsigned 16 bits. Each later column excludes that part. EA on overwrite requires the address owner to overwrite the base. EA live allows the last observed qualifying user if still live at release. Dictionary 16 is a competing value backup. Residual EA is the portion of EA live left after dictionary coverage.

|Window|Free backup|Short|EA on overwrite|EA live|Dictionary 16|Residual EA|
|---|---:|---:|---:|---:|---:|---:|
|compress|72.24|26.37|0.60|5.13|18.08|1.31|
|fp|65.89|47.79|9.35|10.20|18.11|0.00|
|infra|70.04|16.80|3.74|15.18|44.78|1.21|
|int|55.31|27.75|0.83|2.54|14.64|1.06|
|media|63.99|31.31|3.80|10.93|30.14|0.59|
|web|32.30|10.99|2.66|4.83|20.64|0.37|

Six CBP25 AArch64 prefixes, each 400k warm and 2M measured macros. Join the [raw trace reader](../memory/cbp.h) and [existing PIP timing records](../branches/timing.h) by macro and PC. Only registers 0–30, reset at observed PC discontinuities. Rename provisionally at fetch + 5, read at max issue within a macro, write at max finish, retire in order with no width constraint as in the timing source. Baseline register-cycles sum overwrite retire minus rename, excluding committed registers. Release one cycle after the latest of rename, old result readiness, and last issued old reader. For address recovery additionally wait until two cycles after address issue. Check observed address minus register fits ±4095, limited to one input on loads and no offset register on stores. No opcodes to establish an encodable immediate. Grant perfect pinning until the overwrite retires. Dirty speculative state, precise rollback, physical register stalls, extra ports and decode cost remain unmodeled. PIP uses a 1024-entry window, 16-wide fetch, stride prefetch and perfect memory disambiguation.

Control stores low 16 bits, mode and an index in undo metadata per eligible overwrite. At release in time order, use a matching or free upper-48-bit dictionary slot for nonshort values, retaining it through retirement of all referencing entries. With eight slots the residual EA range is 0–4.25%, falling to 0–1.31% with sixteen. Up to 14–29 nonshort requests in a cycle make the idealized dictionary a comparison only. Neither quantity measures speedup. [Jones et al.](https://www.cl.cam.ac.uk/~tmj32/papers/docs/jones09-taco1.pdf) already model backing up released registers. [ATR](https://hlitz.github.io/papers/atr.pdf) exploits atomicity for safe early release without shadow storage. [Physical register sharing](https://patents.google.com/patent/US12498932B1/en) packs unused portions for narrow operations. Any revival needs direct comparison to simple backup storage at equal area, capped increment and release bandwidth, and realistic register pressure.

Reproduction uses `SIMROOT` containing `modern/pipA/a_*/timing.bin` and the original sibling CBP inputs. Their SHA-256 values are in [undo.csv](undo.csv). Preserve the measured prefixes.

    python3 undo.py
    cmp .work/undo.csv undo.csv
    sh undo_control.sh
    cmp .work/undo_control.csv undo_control.csv
