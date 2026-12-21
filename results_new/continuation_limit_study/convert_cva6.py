#!/usr/bin/env python3
"""Convert CVA6 per-branch characterization CSVs (read-only external checkout) to bpsim traces.

Only conditional branches are present in the CVA6 CSVs (JAL is not in the CVA6 gshare stream).
PC is stored as (pc << 1) & 0xffffffff so bpsim's pc>>2 indexing equals CVA6's compressed-aware
PC[..:1] indexing.  ninstr = retirement_ordinal.  Also emits, per workload, the reference B/C
correct counts recorded by the CVA6 observer, for validating bpsim's static-replay ('r') mode.
usage: python3 -I convert_cva6.py [host]   (host = candidate|baseline, default candidate)
"""
import csv, sys
from pathlib import Path

SRC = Path("/Users/satya_anandh/Developer/cva6-sgf-feasibility/verif/sgf_feasibility/build/performance")
DST = Path("/tmp/limit_study/cva6")
WLS = ["coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
       "nettle-aes", "crc32", "edn", "matmult-int"]


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "candidate"
    DST.mkdir(parents=True, exist_ok=True)
    for wl in WLS:
        src = SRC / host / f"{wl}.characterization.csv"
        n = bw = cw = hw = 0
        binit, cinit = [None] * 64, [None] * 64
        with open(src, newline="") as f, open(DST / f"{wl}_{host}.txt", "w") as o:
            for r in csv.DictReader(f):
                pc = (int(r["pc"], 16) << 1) & 0xFFFFFFFF
                t = int(r["actual_taken"])
                o.write(f"0 {r['predict_cycle']} {r['resolve_cycle']} 1 0 {pc:08x} {t} 0 1 0 0 0 "
                        f"{r['retirement_ordinal']} {r['host_mispredict']}\n")
                n += 1
                bi, ci = int(r["b_index"]), int(r["c_index"])
                if binit[bi] is None: binit[bi] = int(r["b_counter"])
                if cinit[ci] is None: cinit[ci] = int(r["c_counter"])
                bw += r["b_correct"] == "0"
                cw += r["c_correct"] == "0"
                hw += r["host_mispredict"] == "1"
        (DST / f"{wl}_{host}.meta").write_text(
            f"branches={n} ref_b_mispredictions={bw} ref_c_mispredictions={cw} host_mispredictions={hw} "
            f"b_init={','.join(str(1 if x is None else x) for x in binit)} "
            f"c_init={','.join(str(1 if x is None else x) for x in cinit)}\n")
        print(wl, host, n, bw, cw, hw, flush=True)


if __name__ == "__main__":
    main()
