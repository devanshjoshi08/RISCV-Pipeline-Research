# Retaining the next control on the caller's cache line

Could a decoded branch following a call be stored on its active return-stack entry? A published [return-stack link](https://patents.google.com/patent/US20190235873A1/en) already remembers a known post-call edge. Here the potential advantage is early availability directly from instruction bytes, including previously unseen sites. [Shotgun](https://users.cs.utah.edu/~vijay/papers/asplos18.pdf) and [BTB-Ferret](https://dhschall.github.io/assets/pdf/BTB_FERRET_MICRO26.pdf) provide relevant line-level prediction mechanisms. This is a headroom test.

```sh
python3 carry/panel.py run gtrace_v2 server spec26
```

Uses the earlier [control edge census](../../frontend/SCREEN.md) after checking every edge file hash, first 500k instructions warm. All caches are eight-way LRU. 128, 1,024 and 8,192 entry full-PC target buffers insert on taken and promote all identified control hits. A 2,048-line metadata cache inserts on any taken control and promotes intervening hit lines. A 32 KiB demand-only I-cache covers inferred contiguous runs. Both line models grant perfect predecode as availability oracles. A 64-entry RAS pushes calls and GTrace taken OTHER controls, supported by the independent [return classification audit](../../branches/checkpoints.md). Accept observed return PCs with a 2–15 byte call length. Check only the next control after a return. No opcode knowledge or decode timing. The optimistic fit test takes unconditional jumps and direct calls with five bytes available or returns with at least one byte within the line containing the final call byte. Actual x86 encodings vary. A stricter test also requires 32 intervening instructions before a matched BTB-hit return and an exit within eight instructions and the same 32-byte block as the return target.

Equal-trace means per thousand instructions. The line controls below are opportunity filters. A line hit may arrive later than RAS metadata.

| Panel | Fit among 8K misses | Beyond line control | Beyond 32 KiB I-cache | Strict fit among 8K misses | Strict with both line misses |
|---|---:|---:|---:|---:|---:|
| GTrace v2 | 0.2212 | 0.0173 | 0.0184 | 0.0481 | 0.0034 |
| LLBP | 0.1562 | 0.0104 | 0.0125 | 0.0393 | 0.0031 |
| SPEC26 | 0.0190 | 0.0011 | 0.0012 | 0.0068 | 0.0003 |

At 128 entries the stricter candidate covers 0.2100, 0.9862 and 0.4009 misses, falling to 0.0360, 0.0243 and 0.0068 beyond an exact previous continuation at that call PC. LLBP has a high concentration in shared kernel code. GTrace Sierra members are related. The weak residual and existing link designs argue against escalating. No new hardware or cycle benefit established.
