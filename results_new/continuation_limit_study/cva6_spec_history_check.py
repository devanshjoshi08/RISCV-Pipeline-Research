#!/usr/bin/env python3
"""On the CVA6 C (speculative) host, how often is the lookup spec GHR different from the true
correct-path history of the 6 preceding conditional branches?  Also: how often does the resolved
(B) GHR differ from the true history (= stale-history opportunity).  Read-only on the CVA6 checkout.
Writes cva6_spec_history_check.csv.   usage: python3 -I cva6_spec_history_check.py
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

SRC = Path("/Users/satya_anandh/Developer/cva6-sgf-feasibility/verif/sgf_feasibility/build/performance/candidate")
OUT = Path(__file__).resolve().parent / "cva6_spec_history_check.csv"
WLS = ["coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
       "nettle-aes", "crc32", "edn", "matmult-int"]


def one(wl):
    h = 0; n = spec_bad = res_diff = after_mis = after_mis_bad = 0; prev_mis = False
    with open(SRC / f"{wl}.characterization.csv", newline="") as f:
        for r in csv.DictReader(f):
            if n >= 6:
                bad = int(r["c_ghr"]) != h
                spec_bad += bad
                res_diff += int(r["b_ghr"]) != h
                if prev_mis:
                    after_mis += 1; after_mis_bad += bad
            n += 1
            prev_mis = r["host_mispredict"] == "1"
            h = ((h << 1) | int(r["actual_taken"])) & 63
    m = max(n - 6, 1)
    return {"workload": wl, "branches": n, "spec_ghr_not_true_history_pct": f"{100*spec_bad/m:.3f}",
            "resolved_ghr_not_true_history_pct": f"{100*res_diff/m:.3f}",
            "first_branch_after_host_mispredict": after_mis,
            "of_which_spec_ghr_wrong_pct": f"{100*after_mis_bad/max(after_mis,1):.3f}"}


def main():
    with ProcessPoolExecutor(5) as ex:
        rows = list(ex.map(one, WLS))
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
