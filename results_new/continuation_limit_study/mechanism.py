#!/usr/bin/env python3
"""Mechanism probe: is stale history harmful because it is *stale* (information loss) or because it is
*inconsistent* (the lag varies with timing, splitting one context over several table entries)?

Compares, per predictor and timing: O (perfect history), F<k> (history that always lags exactly k
branches - stale but perfectly consistent), B (timing-dependent lag, the real stale-history
predictor) and D (speculative history).  Uses /tmp/limit_study/bpsim_f.  Writes mechanism.csv.
"""
import csv, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BP = "/tmp/limit_study/bpsim_f"
SETS = {
    "rtl": ("/tmp/limit_study/traces/{w}_7D.txt", "/tmp/limit_study/traces/{w}_7D.meta",
            ["coremark", "bench_branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
             "nettle-aes", "crc32", "edn", "matmult-int"]),
    "cva6": ("/tmp/limit_study/cva6/{w}_candidate.txt", "/tmp/limit_study/cva6/{w}_candidate.meta",
             ["coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
              "nettle-aes", "crc32", "edn", "matmult-int"]),
}
PREDS = ["gshare:6:6", "gshare:10:10", "gshare:14:14", "gshare:16:16", "gshare:14:20", "tage:12:6:10:10:4:100"]
TIMINGS = [("trace", "t 0"), ("L8", "c 8"), ("L16", "c 16"), ("K8", "b 8")]
LAGS = [1, 2, 3, 4, 8]


def run(args):
    s, w = args
    tp, mp, _ = SETS[s]
    nbr = dict(kv.split("=", 1) for kv in Path(mp.format(w=w)).read_text().split())["branches"]
    lines, labs = [], []
    for tl, tcfg in TIMINGS:
        tm, L = tcfg.split()
        for p in PREDS:
            for pol in "OBD":
                lines.append(f"{tm} {L} 0 1 1 2 0 0 {p} {pol} 0 0"); labs.append((tl, p, pol))
            for k in LAGS:
                lines.append(f"{tm} {L} {k} 1 1 2 0 0 {p} F 0 0"); labs.append((tl, p, f"F{k}"))
    out = subprocess.run([BP, "limit", tp.format(w=w), nbr, "2"], input="\n".join(lines) + "\n",
                         text=True, capture_output=True, check=True).stdout.strip().splitlines()
    return [{"set": s, "workload": w, "timing": tl, "predictor": p, "policy": pol,
             "mispredictions": o.split(",")[12], "mean_unresolved": o.split(",")[15]}
            for (tl, p, pol), o in zip(labs, out)]


def main():
    tasks = [(s, w) for s, v in SETS.items() for w in v[2]]
    rows = [r for rs in ThreadPoolExecutor(10).map(run, tasks) for r in rs]
    with open(HERE / "mechanism.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    # pooled summary
    import collections
    agg = collections.defaultdict(int)
    for r in rows:
        agg[(r["set"], r["timing"], r["predictor"], r["policy"])] += int(r["mispredictions"])
    for s in SETS:
        for tl, _ in TIMINGS:
            for p in PREDS:
                o = agg[(s, tl, p, "O")]
                print(s, tl, p, " ".join(f"{pol}={100*(agg[(s,tl,p,pol)]-o)/o:+.1f}%"
                                         for pol in ["B", "D"] + [f"F{k}" for k in LAGS]))


if __name__ == "__main__":
    main()
