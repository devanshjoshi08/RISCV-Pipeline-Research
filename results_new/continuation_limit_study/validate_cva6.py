#!/usr/bin/env python3
"""Validate bpsim against the CVA6 observer's independent B/C reference predictors.

Static replay ('r' timing: each branch predicted/resolved at the host's recorded cycles, update
visible iff resolve_cycle < predict_cycle), gshare 64/6 on PC[6:1].  CVA6 'B' = resolved history +
checkpoint training = our B; CVA6 'C' = speculative history + checkpoint training = our D.
Seeded = PHT initialised from the first counter value observed per index (the pre-ROI warm state);
cold = all counters 01.  Then the CVA6 host runs themselves (B on baseline host, C on candidate host).
Writes validation_cva6.csv.
"""
import csv, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BPSIM = "/tmp/limit_study/bpsim"
CV = Path("/tmp/limit_study/cva6")
WLS = ["coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
       "nettle-aes", "crc32", "edn", "matmult-int"]


def meta(wl, host):
    return dict(kv.split("=", 1) for kv in (CV / f"{wl}_{host}.meta").read_text().split())


def one(args):
    wl, host = args
    m = meta(wl, host)
    out = {"workload": wl, "host": host, "branches": m["branches"],
           "ref_B": m["ref_b_mispredictions"], "ref_D": m["ref_c_mispredictions"], "host_actual": m["host_mispredictions"]}
    for pol, key in (("B", "b_init"), ("D", "c_init")):
        for seeded in (1, 0):
            env = dict(os.environ)
            if seeded:
                env["BPSIM_GINIT"] = m[key]
            r = subprocess.run([BPSIM, "limit", str(CV / f"{wl}_{host}.txt"), m["branches"], "1"],
                               input=f"r 0 0 1 1 1 0 0 gshare:6:6 {pol} 0 0\n", text=True,
                               capture_output=True, check=True, env=env).stdout.split(",")
            out[f"model_{pol}_{'seeded' if seeded else 'cold'}"] = r[12]
    return out


def main():
    rows = list(ThreadPoolExecutor(10).map(one, [(w, h) for h in ("candidate", "baseline") for w in WLS]))
    with open(HERE / "validation_cva6.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)
    for h in ("candidate", "baseline"):
        s = lambda k: sum(int(r[k]) for r in rows if r["host"] == h)
        print(h, {k: s(k) for k in ("ref_B", "model_B_seeded", "model_B_cold", "ref_D", "model_D_seeded", "model_D_cold", "host_actual")})


if __name__ == "__main__":
    main()
