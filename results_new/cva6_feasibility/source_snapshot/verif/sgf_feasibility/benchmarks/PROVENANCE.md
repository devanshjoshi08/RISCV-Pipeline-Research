# CVA6 pilot benchmark provenance

The pilot rebuilds the existing suite workloads for RV64 rather than reusing
the custom core's RV32 Harvard-memory images.

- CoreMark is vendored from EEMBC CoreMark revision
  `1f483d5b8316753a742cbf5590caf5bd0a4e4777`. It uses the existing suite's
  performance seeds, 2,000-byte data size, ten iterations, and `-O1`.
- `aha-mont64`, `crc32`, `edn`, `huffbench`, `matmult-int`, `nettle-aes`,
  `sglib-combined`, and `statemate` are vendored from Embench-IoT revision
  `09c2ed8c3b7008c95d08b038de4a3f6dc103ed70`. They retain the upstream local
  scale factors, `GLOBAL_SCALE_FACTOR=1`, one cache warmup, and `-O1`.
- `branch_heavy.c` is an RV64 wrapper of
  `programs/c/bench_branch_heavy.c`; its initialization, loop bounds, inputs,
  operations, and checksum are unchanged.

All workloads use `rv64imac_zicsr/lp64`, one flat 256-KiB test memory at
`0x80000000`, and the same ELF/byte image for B and C. A committed 64-bit store
of one to `0x8003f008` starts external measurement. A committed 64-bit store to
`0x8003f000` ends it and carries the functional signature. Neither marker page
is read by a workload.

CoreMark's timer is deliberately logical and deterministic because timing is
measured by the testbench. This prevents B/C cycle differences from becoming
architectural register or memory differences. The CoreMark signature combines
the three independently checked official CRCs and the final CRC. Embench
signatures combine the upstream verification result and benchmark return
value. The branch-heavy signature is its existing checksum.

The two Embench sources use names (`DWORD` and `bits32`) that were 32 bits in
the RV32 suite. Their typedefs are made explicitly 32-bit for RV64; benchmark
operations and inputs are otherwise unchanged.
